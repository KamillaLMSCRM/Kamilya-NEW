from typing import Any, cast
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.trial_limits import assert_can_create_courses
from app.models.courses import Course
from app.modules.audit.service import log_action
from app.modules.courses.release_models import ContentRelease
from app.modules.courses.release_service import build_course_release_snapshot, canonical_json_sha256
from app.modules.lessons.models import Lesson, Module
from app.modules.quizzes.models import Question, Quiz
from app.modules.source_actuality.service import _clone_course


class QuestionCorrectionRequest(BaseModel):
    quiz_id: UUID
    question_id: UUID
    content_release_id: UUID


class QuestionCorrectionDraft(BaseModel):
    course_id: UUID
    quiz_id: UUID
    question_id: UUID


def _snapshot_has_question(snapshot: dict[str, Any], quiz_id: UUID, question_id: UUID) -> bool:
    return any(
        quiz['id'] == str(quiz_id) and any(question['id'] == str(question_id) for question in quiz['questions'])
        for module in snapshot.get('modules', [])
        for lesson in module.get('lessons', [])
        for quiz in lesson.get('quizzes', [])
    )


async def prepare_question_correction(
    db: AsyncSession, tenant_id: UUID, actor_id: UUID, course_id: UUID, request: QuestionCorrectionRequest,
) -> QuestionCorrectionDraft:
    course = await db.scalar(
        select(Course).where(Course.id == course_id, Course.tenant_id == tenant_id).with_for_update()
    )
    if course is None:
        raise HTTPException(404, detail={'code': 'correction_course_not_found'})
    release = await db.scalar(select(ContentRelease).where(
        ContentRelease.id == request.content_release_id,
        ContentRelease.tenant_id == tenant_id,
        ContentRelease.course_id == course_id,
    ))
    if release is None or not _snapshot_has_question(
        cast(dict[str, Any], release.snapshot), request.quiz_id, request.question_id
    ):
        raise HTTPException(404, detail={'code': 'correction_question_not_found'})

    marker = Course.source_analysis['question_correction']
    reused = await db.scalar(select(Course).where(
        Course.tenant_id == tenant_id,
        Course.created_by == actor_id,
        Course.status == 'draft',
        marker['course_id'].astext == str(course_id),
        marker['content_release_id'].astext == str(request.content_release_id),
        marker['question_id'].astext == str(request.question_id),
    ).order_by(Course.created_at.desc()).limit(1))
    if reused is not None:
        metadata = reused.source_analysis['question_correction']
        draft = QuestionCorrectionDraft(course_id=reused.id, quiz_id=metadata['draft_quiz_id'],
                                        question_id=metadata['draft_question_id'])
        saved = await db.scalar(select(Question.id).join(Quiz, Quiz.id == Question.quiz_id)
            .join(Lesson, Lesson.id == Quiz.lesson_id).join(Module, Module.id == Lesson.module_id).where(
                Question.id == draft.question_id, Quiz.id == draft.quiz_id, Quiz.tenant_id == tenant_id,
                Lesson.tenant_id == tenant_id, Module.tenant_id == tenant_id, Module.course_id == draft.course_id,
            ))
        if saved is None:
            raise HTTPException(409, detail={'code': 'correction_draft_question_removed'})
        return draft

    if course.status != 'published' or course.delivery_type != 'native' or course.current_release_id != release.id:
        raise HTTPException(409, detail={'code': 'correction_release_not_current'})
    current = await build_course_release_snapshot(db, course, version=cast(int, release.version), populate_existing=True)
    if canonical_json_sha256(current) != release.snapshot_sha256:
        raise HTTPException(409, detail={'code': 'correction_release_changed'})

    await assert_can_create_courses(db, tenant_id)
    cloned = await _clone_course(db, course=course, tenant_id=tenant_id, actor_id=actor_id,
                                 predecessor_id=None, replacement_id=None, impacted_lesson_ids=set(),
                                 same_source_copy=True)
    node_mapping = cloned.node_mapping or {}
    draft_quiz_id = node_mapping.get(str(request.quiz_id))
    draft_question_id = node_mapping.get(str(request.question_id))
    copied_course = await db.get(Course, cloned.course_id)
    if copied_course is None or not draft_quiz_id or not draft_question_id:
        raise HTTPException(409, detail={'code': 'correction_snapshot_copy_incomplete'})
    copy_metadata = {
        'course_id': str(course_id),
        'content_release_id': str(request.content_release_id),
        'question_id': str(request.question_id),
        'draft_quiz_id': str(draft_quiz_id),
        'draft_question_id': str(draft_question_id),
    }
    cast(Any, copied_course).source_analysis = {**copied_course.source_analysis, 'question_correction': copy_metadata}
    await log_action(db, tenant_id, 'create_question_correction_draft', 'course',
                     resource_id=str(cloned.course_id), user_id=actor_id, details=copy_metadata)
    await db.commit()
    return QuestionCorrectionDraft(course_id=cloned.course_id, quiz_id=draft_quiz_id, question_id=draft_question_id)
