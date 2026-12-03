"""Build and persist immutable course publication snapshots."""

# Snapshot payloads are intentionally heterogeneous JSON; concrete builders
# below provide the structured portions consumed by publication gates.
# mypy: disable-error-code="type-arg,var-annotated,assignment,call-overload,arg-type"

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.modules.courses.models import Course
from app.modules.courses.release_models import ContentRelease
from app.modules.courses.video_practice import public_course_metadata
from app.modules.lessons.models import ContentBlock, Lesson, Module
from app.modules.quizzes.models import Question, Quiz, QuizChoice
from app.modules.scorm.models import ScormPackage


class CourseContentRequiredError(ValueError):
    """A native course snapshot has no learner-usable lesson content."""


class QuizVariantConfigurationError(ValueError):
    """A quiz's optional variant can no longer be built from its saved bank."""


def canonical_json_sha256(payload: dict[str, Any]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _question_snapshot_payload(question: Question, choices: list[QuizChoice]) -> dict[str, Any]:
    result = {
        "id": str(question.id), "text": question.text, "type": question.type,
        "points": question.points, "explanation": question.explanation,
        "order_index": question.order_index, "pool_group": question.pool_group,
        "choices": [{"id": str(choice.id), "text": choice.text, "is_correct": bool(choice.is_correct),
                     "order_index": choice.order_index} for choice in choices],
    }
    # Preserve the legacy snapshot shape for questions created without a quote.
    if getattr(question, "source_quote", None):
        result["source_quote"] = question.source_quote
    return result


async def touch_course(db: AsyncSession, course_id: object, tenant_id: object) -> None:
    """Updates parent Course updated_at timestamp to synchronize content versioning and locking."""
    from sqlalchemy import and_, case, or_, update

    from app.modules.courses.draft_review import DRAFT_REVIEW_VERSION

    editorial_draft = or_(
        Course.source_analysis['evidence_v3']['draft_review']['version'].astext == DRAFT_REVIEW_VERSION,
        and_(Course.status == "draft", Course.source_analysis['source_actuality'].astext.is_not(None)),
    )
    if course_id is not None and tenant_id is not None:
        await db.execute(
            update(Course)
            .where(Course.id == course_id, Course.tenant_id == tenant_id)
            .values(updated_at=func.now(),
                    review_status=case((editorial_draft, 'pending'), else_=Course.review_status),
                    reviewed_by=case((editorial_draft, None), else_=Course.reviewed_by),
                    reviewed_at=case((editorial_draft, None), else_=Course.reviewed_at),
                    review_comment=case((editorial_draft, None), else_=Course.review_comment))
        )


async def touch_course_by_lesson(db: AsyncSession, lesson_id: object, tenant_id: object) -> None:
    """Finds parent Course from lesson_id and synchronizes course content versioning and locking."""
    if not lesson_id or not tenant_id:
        return
    res = await db.execute(
        select(Module.course_id)
        .join(Lesson, Lesson.module_id == Module.id)
        .where(Lesson.id == lesson_id, Lesson.tenant_id == tenant_id)
    )
    course_id = res.scalar_one_or_none()
    if course_id:
        await touch_course(db, course_id, tenant_id)


def _has_visible_text(value: object) -> bool:
    if not isinstance(value, str):
        return False
    return bool(value.replace("\u200b", "").replace("\ufeff", "").strip())


def _native_snapshot_has_usable_content(snapshot: dict[str, Any]) -> bool:
    modules = snapshot.get("modules")
    if not isinstance(modules, list):
        return False
    for module in modules:
        if not isinstance(module, dict):
            continue
        lessons = module.get("lessons")
        if not isinstance(lessons, list):
            continue
        for lesson in lessons:
            if not isinstance(lesson, dict):
                continue
            if _has_visible_text(lesson.get("content")):
                return True
            # Current review and learner clients render lesson.content and
            # quizzes, not the separate content_blocks collection. Do not let
            # an invisible block make an otherwise blank course publishable.
            quizzes = lesson.get("quizzes")
            if isinstance(quizzes, list):
                for quiz in quizzes:
                    if not isinstance(quiz, dict):
                        continue
                    questions = quiz.get("questions")
                    if isinstance(questions, list) and any(
                        isinstance(question, dict) and _has_visible_text(question.get("text"))
                        for question in questions
                    ):
                        return True
    return False


def _require_native_snapshot_content(snapshot: dict[str, Any], course: Course) -> None:
    delivery_type = course.delivery_type
    if isinstance(delivery_type, str) and delivery_type.strip().lower() == "native" and not _native_snapshot_has_usable_content(snapshot):
        raise CourseContentRequiredError("Native course requires at least one usable lesson")
    from app.modules.quizzes.variant_selection import select_question_variant

    for module in snapshot.get('modules', []):
        for lesson in module.get('lessons', []):
            for quiz in lesson.get('quizzes', []):
                config = quiz.get('variant_config')
                if config:
                    try:
                        select_question_variant(quiz['questions'], config, {'quiz': quiz['id']})
                    except ValueError as exc:
                        raise QuizVariantConfigurationError(str(quiz['id'])) from exc


def _uuid_strings(values: object) -> list[str]:
    if not isinstance(values, list):
        return []
    return sorted({str(value) for value in values if value})


async def build_course_release_snapshot(
    db: AsyncSession,
    course: Course,
    *,
    version: int,
    populate_existing: bool = False,
) -> dict[str, Any]:
    modules = (
        (
            await db.execute(
                select(Module)
                .where(Module.course_id == course.id, Module.tenant_id == course.tenant_id)
                .order_by(Module.order_index, Module.id)
                .execution_options(populate_existing=populate_existing)
            )
        )
        .scalars()
        .all()
    )
    module_ids = [module.id for module in modules]

    lessons = []
    if module_ids:
        lessons = (
            (
                await db.execute(
                    select(Lesson)
                    .where(
                        Lesson.module_id.in_(module_ids),
                        Lesson.tenant_id == course.tenant_id,
                    )
                    .order_by(Lesson.module_id, Lesson.order_index, Lesson.id)
                    .execution_options(populate_existing=populate_existing)
                )
            )
            .scalars()
            .all()
        )
    lesson_ids = [lesson.id for lesson in lessons]

    blocks = []
    quizzes = []
    if lesson_ids:
        blocks = (
            (
                await db.execute(
                    select(ContentBlock)
                    .join(Lesson, Lesson.id == ContentBlock.lesson_id)
                    .where(ContentBlock.lesson_id.in_(lesson_ids), Lesson.tenant_id == course.tenant_id)
                    .order_by(ContentBlock.lesson_id, ContentBlock.order_index, ContentBlock.id)
                    .execution_options(populate_existing=populate_existing)
                )
            )
            .scalars()
            .all()
        )
        quizzes = (
            (
                await db.execute(
                    select(Quiz)
                    .where(
                        Quiz.lesson_id.in_(lesson_ids),
                        Quiz.tenant_id == course.tenant_id,
                    )
                    .order_by(Quiz.lesson_id, Quiz.created_at, Quiz.id)
                    .execution_options(populate_existing=populate_existing)
                )
            )
            .scalars()
            .all()
        )

    quiz_ids = [quiz.id for quiz in quizzes]
    questions = []
    if quiz_ids:
        questions = (
            (
                await db.execute(
                    select(Question)
                    .join(Quiz, Quiz.id == Question.quiz_id)
                    .where(
                        Question.quiz_id.in_(quiz_ids),
                        Quiz.tenant_id == course.tenant_id,
                    )
                    .order_by(Question.quiz_id, Question.order_index, Question.id)
                    .execution_options(populate_existing=populate_existing)
                )
            )
            .scalars()
            .all()
        )
    question_ids = [question.id for question in questions]

    choices = []
    if question_ids:
        choices = (
            (
                await db.execute(
                    select(QuizChoice)
                    .where(QuizChoice.question_id.in_(question_ids))
                    .order_by(QuizChoice.question_id, QuizChoice.order_index, QuizChoice.id)
                    .execution_options(populate_existing=populate_existing)
                )
            )
            .scalars()
            .all()
        )

    blocks_by_lesson: dict[UUID, list[ContentBlock]] = {}
    for block in blocks:
        blocks_by_lesson.setdefault(block.lesson_id, []).append(block)
    quizzes_by_lesson: dict[UUID, list[Quiz]] = {}
    for quiz in quizzes:
        quizzes_by_lesson.setdefault(quiz.lesson_id, []).append(quiz)
    questions_by_quiz: dict[UUID, list[Question]] = {}
    for question in questions:
        questions_by_quiz.setdefault(question.quiz_id, []).append(question)
    choices_by_question: dict[UUID, list[QuizChoice]] = {}
    for choice in choices:
        choices_by_question.setdefault(choice.question_id, []).append(choice)
    lessons_by_module: dict[UUID, list[Lesson]] = {}
    for lesson in lessons:
        lessons_by_module.setdefault(lesson.module_id, []).append(lesson)

    document_ids = set(_uuid_strings(course.source_document_ids))
    if course.source_instruction_id:
        document_ids.add(str(course.source_instruction_id))
    for lesson in lessons:
        document_ids.update(_uuid_strings(lesson.source_document_ids))

    documents = []
    if document_ids:
        parsed_ids = []
        for document_id in document_ids:
            try:
                parsed_ids.append(UUID(document_id))
            except ValueError:
                continue
        if parsed_ids:
            documents = (
                (
                    await db.execute(
                        select(Document)
                        .where(
                            Document.id.in_(parsed_ids),
                            Document.tenant_id == course.tenant_id,
                        )
                        .order_by(Document.source_family_id, Document.version, Document.id)
                        .execution_options(populate_existing=populate_existing)
                    )
                )
                .scalars()
                .all()
            )

    scorm_packages = (
        (
            await db.execute(
                select(ScormPackage)
                .where(
                    ScormPackage.course_id == course.id,
                    ScormPackage.tenant_id == course.tenant_id,
                )
                .order_by(ScormPackage.created_at, ScormPackage.id)
                .execution_options(populate_existing=populate_existing)
            )
        )
        .scalars()
        .all()
    )

    def question_payload(question: Question) -> dict[str, Any]:
        return _question_snapshot_payload(question, choices_by_question.get(question.id, []))

    def quiz_payload(quiz: Quiz) -> dict[str, Any]:
        payload = {
            "id": str(quiz.id),
            "title": quiz.title,
            "pass_score": quiz.pass_score,
            "time_limit": quiz.time_limit,
            "attempt_limit": quiz.attempt_limit,
            "deferral_days": quiz.deferral_days,
            "review_status": quiz.review_status,
            "questions": [question_payload(question) for question in questions_by_quiz.get(quiz.id, [])],
        }
        # Do not alter immutable legacy release payloads when variants are off.
        if quiz.variant_config:
            payload["variant_config"] = quiz.variant_config
        return payload

    def lesson_payload(lesson: Lesson) -> dict[str, Any]:
        return {
            "id": str(lesson.id),
            "title": lesson.title,
            "content_type": lesson.content_type,
            "content": lesson.content,
            "duration_seconds": lesson.duration_seconds,
            "order_index": lesson.order_index,
            "source_document_ids": _uuid_strings(lesson.source_document_ids),
            "source_references": lesson.source_references or [],
            "source_validation_status": lesson.source_validation_status,
            "content_blocks": [
                {
                    "id": str(block.id),
                    "block_type": block.block_type,
                    "content": block.content,
                    "metadata": block.metadata_,
                    "order_index": block.order_index,
                }
                for block in blocks_by_lesson.get(lesson.id, [])
            ],
            "quizzes": [quiz_payload(quiz) for quiz in quizzes_by_lesson.get(lesson.id, [])],
        }

    return {
        "schema_version": 1,
        "release_version": version,
        "course": {
            "id": str(course.id),
            "tenant_id": str(course.tenant_id),
            "title": course.title,
            "description": course.description,
            "delivery_type": course.delivery_type,
            "ai_generated": bool(course.ai_generated),
            "source_instruction_id": (str(course.source_instruction_id) if course.source_instruction_id else None),
            "source_instruction_version_at": (
                course.source_instruction_version_at.isoformat() if course.source_instruction_version_at else None
            ),
            "source_document_ids": _uuid_strings(course.source_document_ids),
            "source_strategy": course.source_strategy,
            "source_combination_goal": course.source_combination_goal,
            "source_analysis": public_course_metadata(course.source_analysis or {}),
            "review_status": course.review_status,
            "reviewed_by": str(course.reviewed_by) if course.reviewed_by else None,
            "reviewed_at": (course.reviewed_at.isoformat() if course.reviewed_at else None),
            "review_comment": course.review_comment,
        },
        "source_documents": [
            {
                "id": str(document.id),
                "source_family_id": str(document.source_family_id),
                "version": document.version,
                "title": document.title,
                "filename": document.filename,
                "category": document.category,
                "content_type": document.content_type,
                "file_size": document.size,
                "content_sha256": document.content_sha256,
            }
            for document in documents
        ],
        "modules": [
            {
                "id": str(module.id),
                "title": module.title,
                "description": module.description,
                "order_index": module.order_index,
                "lessons": [lesson_payload(lesson) for lesson in lessons_by_module.get(module.id, [])],
            }
            for module in modules
        ],
        "scorm_packages": [
            {
                "id": str(package.id),
                "version": package.version,
                "title": package.title,
                "entrypoint": package.entrypoint,
                "original_filename": (package.manifest_json or {}).get("original_filename"),
                "content_sha256": (package.manifest_json or {}).get("sha256"),
            }
            for package in scorm_packages
        ],
    }


async def create_course_release(
    db: AsyncSession,
    course: Course,
    *,
    published_by: UUID | None,
    require_usable_content: bool = False,
) -> ContentRelease:
    # Serialize version allocation per tenant/course.  Without this lock two
    # concurrent publishes can both compute the same max+1 version.
    locked = await db.scalar(
        select(Course).where(Course.id == course.id, Course.tenant_id == course.tenant_id).with_for_update()
    )
    if locked is not None:
        course = locked
    latest_version = await db.scalar(
        select(func.max(ContentRelease.version)).where(
            ContentRelease.course_id == course.id,
            ContentRelease.tenant_id == course.tenant_id,
        )
    )
    version = int(latest_version or 0) + 1
    snapshot = await build_course_release_snapshot(db, course, version=version)
    if require_usable_content:
        _require_native_snapshot_content(snapshot, course)
    release = ContentRelease(
        tenant_id=course.tenant_id,
        course_id=course.id,
        version=version,
        snapshot=snapshot,
        snapshot_sha256=canonical_json_sha256(snapshot),
        published_by=published_by,
    )
    db.add(release)
    await db.flush()
    course.current_release_id = release.id
    await db.flush()
    return release


async def create_course_release_from_snapshot(
    db: AsyncSession,
    course: Course,
    snapshot: dict[str, Any],
    *,
    published_by: UUID | None,
    require_usable_content: bool = False,
) -> ContentRelease:
    """Persist a release from an already-frozen approval snapshot."""
    locked = await db.scalar(
        select(Course).where(Course.id == course.id, Course.tenant_id == course.tenant_id).with_for_update()
    )
    if locked is not None:
        course = locked
    latest_version = await db.scalar(
        select(func.max(ContentRelease.version)).where(
            ContentRelease.course_id == course.id,
            ContentRelease.tenant_id == course.tenant_id,
        )
    )
    version = int(latest_version or 0) + 1
    # Candidate revision numbering and publication versioning are independent.
    # Preserve the approved content while recording the actual release version.
    release_snapshot = copy.deepcopy(snapshot)
    release_snapshot["release_version"] = version
    if require_usable_content:
        _require_native_snapshot_content(release_snapshot, course)
    release = ContentRelease(
        tenant_id=course.tenant_id,
        course_id=course.id,
        version=version,
        snapshot=release_snapshot,
        snapshot_sha256=canonical_json_sha256(release_snapshot),
        published_by=published_by,
    )
    db.add(release)
    await db.flush()
    course.current_release_id = release.id
    await db.flush()
    return release


async def ensure_course_release(
    db: AsyncSession,
    course: Course,
    *,
    published_by: UUID | None = None,
) -> ContentRelease:
    """Return the immutable release for a published course.

    Courses published before release evidence was introduced can legitimately
    have ``current_release_id = NULL``. Locking the course row makes the repair
    idempotent when assignment and learner requests arrive concurrently. The
    snapshot is built from the exact published content that is about to become
    evidence-bearing; it is never synthesized from a partial quiz payload.
    """
    if course.status != "published":
        raise ValueError("Course must be published before creating a release")

    locked_course = await db.scalar(
        select(Course)
        .where(
            Course.id == course.id,
            Course.tenant_id == course.tenant_id,
        )
        .with_for_update()
    )
    if locked_course is None:
        raise ValueError("Course not found")

    if locked_course.current_release_id is not None:
        release = await db.scalar(
            select(ContentRelease).where(
                ContentRelease.id == locked_course.current_release_id,
                ContentRelease.course_id == locked_course.id,
                ContentRelease.tenant_id == locked_course.tenant_id,
            )
        )
        if release is None:
            raise ValueError("Course release evidence is inconsistent")
        return release

    return await create_course_release(
        db,
        locked_course,
        published_by=published_by,
    )
