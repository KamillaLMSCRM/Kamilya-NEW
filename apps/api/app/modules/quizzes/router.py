"""Quiz API router"""

import logging
from datetime import UTC, datetime
from typing import Annotated, Any, cast
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import true

from app.core.auth import get_current_user, require_role
from app.core.db import get_db
from app.models.courses import Course
from app.models.users import User
from app.modules.courses.access import AUTHORING_ROLES, require_lesson_access
from app.modules.courses.localizations import Language, localized_quiz_fields
from app.modules.courses.release_service import touch_course_by_lesson
from app.modules.editor_assistant.router import router as editor_assistant_router
from app.modules.enrollments.context import current_enrollment, scoped_enrollment_id
from app.modules.enrollments.occurrences import is_current_occurrence
from app.modules.proctoring.models import ProctoringAttemptOutcome, ProctoringPolicy, ProctoringSession
from app.modules.proctoring.states import SessionState
from app.modules.quizzes.ai import generate_quiz_draft as build_quiz_draft
from app.modules.quizzes.assignment_models import QuizAssignment
from app.modules.quizzes.matching import MATCHING_PAIRS, validate_pair_labels
from app.modules.quizzes.models import Question, Quiz, QuizAttempt, QuizChoice, QuizVariantAttempt
from app.modules.quizzes.schemas import (
    GroupedCourse,
    GroupedLesson,
    GroupedModule,
    OrphanQuiz,
    QuestionCreate,
    QuestionUpdate,
    QuizAttemptResponse,
    QuizChoiceCreate,
    QuizChoiceUpdate,
    QuizChoiceUpsert,
    QuizCreate,
    QuizGenerateRequest,
    QuizGenerateResponse,
    QuizGroupedResponse,
    QuizPreviewResultResponse,
    QuizResponse,
    QuizResultResponse,
    QuizSubmission,
    QuizUpdate,
    VariantConfig,
)
from app.modules.quizzes.service import (
    evaluate_quiz_submission,
    get_quiz_stats,
    get_quiz_with_questions,
    get_quizzes_with_questions,
    get_user_attempts,
    grade_quiz,
)
from app.modules.quizzes.variant_attempts import (
    ReleasedQuizVariant,
    active_variant_selection,
    public_variant_questions,
    resolve_released_variant,
    start_variant_selection,
    variant_conflict,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/quizzes", tags=["quizzes"])
router.include_router(editor_assistant_router)


def _invalidate_question_source_quote(question: Question) -> None:
    """A content edit invalidates a generation-time quotation."""
    question.source_quote = None  # type: ignore[assignment]


async def _require_quiz_tenant(db: AsyncSession, quiz_id: UUID, tenant_id: UUID) -> Quiz:
    """Resolve a quiz only inside the caller's tenant boundary."""
    result = await db.execute(select(Quiz).where(Quiz.id == quiz_id, Quiz.tenant_id == tenant_id))
    quiz = result.scalar_one_or_none()
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


async def _require_quiz_access(
    db: AsyncSession,
    quiz_id: UUID,
    user: User,
    *,
    active_only: bool = False,
) -> Quiz:
    quiz = await _require_quiz_tenant(db, quiz_id, user.tenant_id)
    if quiz.lesson_id is None:
        if user.role not in AUTHORING_ROLES:
            raise HTTPException(status_code=404, detail="Quiz not found")
        return quiz
    await require_lesson_access(db, quiz.lesson_id, user)
    from app.modules.enrollments.access_service import (
        AssignmentWindowExpiredError,
        assignment_window_error,
        require_active_enrollment_window,
        require_assignment_enrollment_read_access,
    )
    from app.modules.lessons.models import Lesson, Module

    course_id = await db.scalar(
        select(Module.course_id).join(Lesson, Lesson.module_id == Module.id).where(Lesson.id == quiz.lesson_id)
    )
    if course_id is not None:
        try:
            guard = require_active_enrollment_window if active_only else require_assignment_enrollment_read_access
            await guard(
                db,
                user_id=user.id,
                tenant_id=user.tenant_id,
                course_id=course_id,
                enrollment_id=getattr(user, "assignment_access_enrollment_id", None),
            )
        except AssignmentWindowExpiredError as exc:
            raise assignment_window_error(exc) from exc
    if quiz.review_status == "needs_review" and user.role not in AUTHORING_ROLES:
        raise HTTPException(status_code=409, detail="Quiz is awaiting methodologist review")
    return quiz


async def _require_quiz_preview_access(db: AsyncSession, quiz_id: UUID, user: User) -> Quiz:
    """Allow tenant content roles to preview draft or published quiz scoring."""
    quiz = await _require_quiz_tenant(db, quiz_id, cast(UUID, user.tenant_id))
    if user.role not in AUTHORING_ROLES:
        raise HTTPException(status_code=404, detail="Quiz not found")
    if quiz.lesson_id is not None:
        await require_lesson_access(db, cast(UUID, quiz.lesson_id), user)
    return quiz


async def _ensure_quiz_has_no_attempts(
    db: AsyncSession,
    quiz_id: UUID,
    tenant_id: UUID,
) -> None:
    """Keep completed assessment history immutable."""
    result = await db.execute(
        select(QuizAttempt.id)
        .where(
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.tenant_id == tenant_id,
        )
        .limit(1)
    )
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=409,
            detail=(
                "Тест уже проходили обучающиеся. Его вопросы и параметры нельзя "
                "изменять; создайте новую версию теста."
            ),
        )


async def _validate_variant_config(db: AsyncSession, quiz_id: UUID, config: VariantConfig | None) -> None:
    """Fail closed when an optional author-defined selection cannot be served."""
    if config is None:
        return
    questions = list((await db.scalars(select(Question).where(Question.quiz_id == quiz_id))).all())
    by_id = {cast(UUID, question.id): question for question in questions}
    mandatory = set(config.mandatory_question_ids)
    if not mandatory.issubset(by_id):
        raise HTTPException(status_code=422, detail="Mandatory question does not belong to this quiz")
    if config.question_count > len(questions):
        raise HTTPException(status_code=422, detail="Variant question count exceeds available questions")
    for topic, count in config.topic_quotas.items():
        if sum(question.pool_group == topic for question in questions) < count:
            raise HTTPException(status_code=422, detail=f"Topic quota is infeasible for '{topic}'")


@router.get("", response_model=list[QuizResponse])
async def list_quizzes(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """List all quizzes for the current tenant.

    Previously did N+1 (one get_quiz_with_questions() call per quiz,
    each issuing 3 queries). Now uses get_quizzes_with_questions() to
    batch into 3 total queries regardless of quiz count.
    """
    result = await db.execute(select(Quiz).where(Quiz.tenant_id == user.tenant_id).order_by(Quiz.created_at.desc()))
    quiz_ids = [q.id for q in result.scalars().all()]
    return await get_quizzes_with_questions(db, quiz_ids, user.tenant_id)


@router.get("/grouped", response_model=QuizGroupedResponse)
async def list_quizzes_grouped(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """List quizzes grouped by course → module → lesson → quiz.

    Replaces the previous client-side cascade that depended on lazy
    `/courses/{id}/preview` fetches and produced misleading "orphan"
    buckets when previews had not yet loaded.

    Surfaces:
    - Grouped tree (course/module/lesson, with quiz nested under lesson)
    - Orphan quizzes (lesson_id null OR lesson_id pointing to non-existent row)

    Two query plan:
    1. Single SELECT joining courses → modules → lessons → quizzes,
       scoped by tenant_id via RLS. Eager-loads everything we need.
    2. Single SELECT for orphans (quizzes without valid lesson_id).

    Both queries are filtered by tenant_id and use index-friendly
    WHERE clauses; total response size is O(quizzes) per tenant.
    """
    from app.modules.courses.models import Course
    from app.modules.lessons.models import Module

    # Query 1: full tree with quizzes joined
    # Use selectinload for module→lesson to avoid N+1 on lessons.
    courses_result = await db.execute(
        select(Course)
        .where(Course.tenant_id == user.tenant_id)
        .options(
            selectinload(Course.modules).selectinload(Module.lessons),
        )
        .order_by(Course.created_at.desc())
    )
    courses = courses_result.scalars().unique().all()

    # Pre-fetch quizzes for all lessons in one query, then batch-fetch
    # their questions+choices in 2 more queries (total 3) instead of 3
    # per quiz. See get_quizzes_with_questions().
    lesson_ids: list[UUID] = [lesson.id for course in courses for module in course.modules for lesson in module.lessons]
    quizzes_by_lesson: dict[UUID, dict] = {}
    if lesson_ids:
        quizzes_rows = (
            (
                await db.execute(
                    select(Quiz).where(
                        Quiz.lesson_id.in_(lesson_ids),
                        Quiz.tenant_id == user.tenant_id,
                    )
                )
            )
            .scalars()
            .all()
        )
        quiz_ids = [q.id for q in quizzes_rows]
        quiz_data_list = await get_quizzes_with_questions(db, quiz_ids, user.tenant_id)
        for quiz_data in quiz_data_list:
            quizzes_by_lesson[quiz_data["lesson_id"]] = quiz_data

    # Build grouped response
    grouped_courses: list[GroupedCourse] = []
    for course in courses:
        grouped_modules: list[GroupedModule] = []
        for module in sorted(course.modules, key=lambda m: (m.order_index, m.title)):
            grouped_lessons: list[GroupedLesson] = []
            for lesson in sorted(module.lessons, key=lambda l: (l.order_index, l.title)):
                quiz = quizzes_by_lesson.get(lesson.id)
                grouped_lessons.append(
                    GroupedLesson(
                        id=lesson.id,
                        title=lesson.title,
                        order_index=lesson.order_index,
                        quiz=quiz,
                    )
                )
            grouped_modules.append(
                GroupedModule(
                    id=module.id,
                    title=module.title,
                    order_index=module.order_index,
                    lessons=grouped_lessons,
                )
            )
        grouped_courses.append(
            GroupedCourse(
                id=course.id,
                title=course.title,
                status=course.status,
                modules=grouped_modules,
            )
        )

    # Query 2: orphan quizzes (lesson_id null OR lesson_id pointing to a
    # lesson that doesn't exist anymore). These surface separately so
    # the methodologist sees them and can either re-link or delete.
    # We exclude quizzes already accounted for in the tree above.
    orphan_quizzes_result = await db.execute(
        select(Quiz)
        .where(
            Quiz.tenant_id == user.tenant_id,
            or_(
                Quiz.lesson_id.is_(None),
                Quiz.lesson_id.notin_(lesson_ids) if lesson_ids else true(),
            ),
        )
        .order_by(Quiz.created_at.desc())
    )
    orphan_quizzes = orphan_quizzes_result.scalars().all()
    orphans: list[OrphanQuiz] = []
    for q in orphan_quizzes:
        quiz_data = await get_quiz_with_questions(db, q.id, user.tenant_id)
        if quiz_data:
            orphans.append(OrphanQuiz(quiz=quiz_data, lesson_id=q.lesson_id))

    return QuizGroupedResponse(courses=grouped_courses, orphans=orphans)


@router.get("/enrolled")
async def list_enrolled_quizzes(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List quizzes from courses the user is enrolled in, with attempt status."""
    from app.modules.courses.models import Course
    from app.modules.enrollments.models import Enrollment
    from app.modules.lessons.models import Lesson, Module
    from app.modules.quizzes.models import QuizAttempt

    enrollment_query = (
        select(Enrollment.course_id)
        .join(Course, Course.id == Enrollment.course_id)
        .where(
            Enrollment.user_id == user.id,
            Enrollment.tenant_id == user.tenant_id,
            Course.tenant_id == user.tenant_id,
            Course.status == "published",
        )
    )
    assignment_enrollment_id = getattr(user, "assignment_access_enrollment_id", None)
    if assignment_enrollment_id is not None:
        enrollment_query = enrollment_query.where(Enrollment.id == assignment_enrollment_id)
    else:
        enrollment_query = enrollment_query.where(
            Enrollment.status.notin_(("cancelled", "superseded")),
            is_current_occurrence(),
        )
    enrollments = await db.execute(enrollment_query)
    course_ids = list(dict.fromkeys(r[0] for r in enrollments.fetchall()))
    if not course_ids:
        return []
    current_by_course = {
        course_id: await current_enrollment(db, tenant_id=user.tenant_id, user_id=user.id, course_id=course_id)
        for course_id in course_ids
    }
    current_ids = [item.id for item in current_by_course.values() if item]

    lessons_q = await db.execute(
        select(Lesson.id, Lesson.title, Module.title.label("module_title"), Module.course_id)
        .join(Module, Lesson.module_id == Module.id)
        .where(Module.course_id.in_(course_ids))
    )
    lesson_rows = lessons_q.fetchall()
    lesson_ids = [r[0] for r in lesson_rows]
    lesson_map = {str(r[0]): {"title": r[1], "module_title": r[2], "course_id": str(r[3])} for r in lesson_rows}

    if not lesson_ids:
        return []

    quizzes_q = await db.execute(
        select(Quiz).where(
            Quiz.lesson_id.in_(lesson_ids),
            Quiz.tenant_id == user.tenant_id,
            Quiz.review_status == "approved",
        )
    )
    quizzes = {str(q.lesson_id): q for q in quizzes_q.scalars().all()}
    if not quizzes:
        return []

    attempts_q = await db.execute(
        select(
            QuizAttempt.quiz_id,
            QuizAttempt.score_percent,
            QuizAttempt.passed,
            QuizAttempt.completed_at,
            func.count(QuizAttempt.id).label("attempts_count"),
        )
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.tenant_id == user.tenant_id,
            QuizAttempt.quiz_id.in_([q.id for q in quizzes.values()]),
            QuizAttempt.enrollment_id.in_(current_ids),
        )
        .group_by(QuizAttempt.quiz_id, QuizAttempt.score_percent, QuizAttempt.passed, QuizAttempt.completed_at)
        .order_by(QuizAttempt.completed_at.desc())
    )
    attempts = attempts_q.fetchall()
    attempt_map = {}
    for a in attempts:
        qid = str(a[0])
        if qid not in attempt_map:
            attempt_map[qid] = {
                "score_percent": a[1],
                "passed": a[2],
                "completed_at": a[3].isoformat() if a[3] else None,
                "attempts_count": a[4],
            }
        elif a[2] and not attempt_map[qid]["passed"]:
            attempt_map[qid] = {
                "score_percent": a[1],
                "passed": a[2],
                "completed_at": a[3].isoformat() if a[3] else None,
                "attempts_count": a[4],
            }
        else:
            attempt_map[qid]["attempts_count"] = (attempt_map[qid].get("attempts_count") or 0) + a[4]

    out = []
    from datetime import datetime, timedelta

    from app.models.progress import Progress

    now = datetime.now(UTC)
    for lid, quiz in quizzes.items():
        li = lesson_map.get(lid, {})
        att = attempt_map.get(str(quiz.id))
        current = current_by_course.get(UUID(li.get("course_id"))) if li.get("course_id") else None
        progress_enrollment_id = scoped_enrollment_id(current)

        # Compute is_expired from progress.completed_at + deferral_days
        is_expired = False
        prog_result = await db.execute(
            select(Progress.completed_at).where(
                Progress.user_id == user.id,
                Progress.lesson_id == quiz.lesson_id,
                Progress.tenant_id == user.tenant_id,
                Progress.enrollment_id == progress_enrollment_id,
            )
        )
        prog_completed_at = prog_result.scalar_one_or_none()
        if prog_completed_at:
            is_expired = now > prog_completed_at + timedelta(days=quiz.deferral_days)

        out.append(
            {
                "quiz_id": str(quiz.id),
                "quiz_title": quiz.title,
                "lesson_title": li.get("title", ""),
                "module_title": li.get("module_title", ""),
                "course_id": li.get("course_id", ""),
                "pass_score": quiz.pass_score,
                "deferral_days": quiz.deferral_days,
                "attempt_limit": quiz.attempt_limit,
                "score_percent": att["score_percent"] if att else None,
                "passed": att["passed"] if att else False,
                "completed_at": att["completed_at"] if att else None,
                "attempts_count": att["attempts_count"] if att else 0,
                "is_expired": is_expired,
            }
        )

    out.sort(key=lambda x: (x["passed"], x.get("completed_at") or ""))
    return out


@router.get("/by-lesson/{lesson_id}", response_model=QuizResponse)
async def get_quiz_by_lesson(
    lesson_id: UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """Get quiz for a given lesson (only returns first quiz if multiple exist)."""
    await require_lesson_access(db, lesson_id, user)
    result = await db.execute(
        select(Quiz).where(Quiz.lesson_id == lesson_id, Quiz.tenant_id == user.tenant_id).limit(1)
    )
    quiz = result.scalar_one_or_none()
    if not quiz:
        raise HTTPException(status_code=404, detail="No quiz for this lesson")
    variant = await _learner_variant(db, quiz, user)
    if variant is not None:
        return _variant_metadata(quiz, variant)
    return await get_quiz_with_questions(
        db,
        quiz.id,
        user.tenant_id,
        include_correct_answers=user.role in {"methodologist", "superadmin"},
        include_explanations=user.role in {"methodologist", "superadmin"},
    )


@router.get("/{quiz_id}", response_model=QuizResponse)
async def get_quiz(
    quiz_id: UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
    language: Language | None = None,
):
    """Get a quiz, exposing answer keys only to authoring roles."""
    authorized_quiz = await _require_quiz_access(db, quiz_id, user)
    variant = await _learner_variant(db, authorized_quiz, user)
    if variant is not None:
        return await _variant_view(db, authorized_quiz, user, variant, language, await active_variant_selection(db, variant))
    quiz = await get_quiz_with_questions(
        db,
        quiz_id,
        user.tenant_id,
        include_correct_answers=user.role in {"methodologist", "superadmin"},
        include_explanations=user.role in {"methodologist", "superadmin"},
    )
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    structured_learner = user.role == "student" and any(q["type"] in {"ordering", MATCHING_PAIRS} for q in quiz["questions"])
    if (language or structured_learner) and authorized_quiz.lesson_id:
        from app.modules.lessons.models import Lesson, Module

        course = await db.scalar(select(Course).join(Module, Module.course_id == Course.id)
                                 .join(Lesson, Lesson.module_id == Module.id)
                                 .where(Lesson.id == authorized_quiz.lesson_id, Course.tenant_id == user.tenant_id))
        if course and structured_learner:
            link_enrollment_id = getattr(user, "assignment_access_enrollment_id", None)
            if link_enrollment_id is not None:
                quiz["attempt_enrollment_id"] = link_enrollment_id
            else:
                enrollment = await current_enrollment(db, tenant_id=user.tenant_id, user_id=user.id, course_id=cast(UUID, course.id))
                if enrollment is not None:
                    quiz["attempt_enrollment_id"] = enrollment.id
        if course and language:
            locale = await localized_quiz_fields(db, course, user, language)
            quiz["title"] = locale.get(f"quiz.{quiz_id}.title", quiz["title"])
            for question in quiz["questions"]:
                question["text"] = locale.get(f"question.{question['id']}.text", question["text"])
                if question.get("explanation") is not None:
                    question["explanation"] = locale.get(f"question.{question['id']}.explanation", question["explanation"])
                for choice in question["choices"]:
                    choice["text"] = locale.get(f"choice.{choice['id']}.text", choice["text"])
    return quiz


async def _learner_variant(db: AsyncSession, quiz: Quiz, user: User) -> ReleasedQuizVariant | None:
    if user.role != 'student':
        return None
    return await resolve_released_variant(db, quiz, UUID(str(user.tenant_id)), UUID(str(user.id)),
        access_enrollment_id=getattr(user, 'assignment_access_enrollment_id', None))


def _variant_metadata(quiz: Quiz, variant: ReleasedQuizVariant) -> dict[str, Any]:
    return {key: variant.bank[key] for key in ('id', 'title', 'pass_score', 'time_limit', 'attempt_limit', 'deferral_days', 'review_status')} | {
        'lesson_id': quiz.lesson_id, 'questions': [], 'variant_enabled': True,
        'attempt_enrollment_id': variant.enrollment.id,
    }


async def _variant_view(
    db: AsyncSession, quiz: Quiz, user: User, variant: ReleasedQuizVariant,
    language: Language | None, selection: QuizVariantAttempt | None,
) -> dict[str, Any]:
    view = _variant_metadata(quiz, variant)
    if selection is not None:
        view['variant_attempt_id'] = selection.id
        view['variant_started_at'] = selection.created_at
        view['questions'] = public_variant_questions(variant, selection)
    if language is not None:
        fields = await localized_quiz_fields(db, variant.course, user, language)
        view['title'] = fields.get(f'quiz.{quiz.id}.title', view['title'])
        for question in view['questions']:
            question['text'] = fields.get(f"question.{question['id']}.text", question['text'])
            for choice in question['choices']:
                choice['text'] = fields.get(f"choice.{choice['id']}.text", choice['text'])
    return view


@router.post('/{quiz_id}/variant-attempts/start', response_model=QuizResponse)
async def start_quiz_variant(
    quiz_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(require_role('student'))],
    language: Language | None = None,
) -> dict[str, Any]:
    quiz = await _require_quiz_access(db, quiz_id, user, active_only=True)
    variant = await _learner_variant(db, quiz, user)
    if variant is None:
        raise variant_conflict('variant_not_available')
    from app.modules.quizzes.service import _is_quiz_expired

    if await _is_quiz_expired(db, quiz, cast(UUID, user.id), cast(UUID, user.tenant_id)):
        raise variant_conflict('variant_assignment_expired')
    selection = await start_variant_selection(db, variant)
    return await _variant_view(db, quiz, user, variant, language, selection)


async def _attempts_pending_review(
    db: AsyncSession, *, user: User, quiz_id: UUID, attempt_ids: list[UUID]
) -> set[UUID]:
    """Attempts whose recording has no reviewer decision yet."""

    if not attempt_ids:
        return set()

    from app.modules.proctoring.models import ProctoringReview, ProctoringSession

    reviewed_sessions = select(ProctoringReview.session_id).where(
        ProctoringReview.tenant_id == user.tenant_id
    )
    rows = (
        await db.execute(
            select(ProctoringSession.quiz_attempt_id).where(
                ProctoringSession.tenant_id == user.tenant_id,
                ProctoringSession.quiz_id == quiz_id,
                ProctoringSession.quiz_attempt_id.in_(attempt_ids),
                ProctoringSession.id.not_in(reviewed_sessions),
            )
        )
    ).scalars()
    return {row for row in rows if row is not None}


async def _recording_for_submission(
    db: AsyncSession, *, user: User, quiz_id: UUID
) -> ProctoringSession | None:
    """Lock the learner's unused recording before creating an attempt."""

    from app.modules.media import service as media_service
    session = (
        await db.execute(
            select(ProctoringSession)
            .where(
                ProctoringSession.tenant_id == user.tenant_id,
                ProctoringSession.user_id == user.id,
                ProctoringSession.quiz_id == quiz_id,
                ProctoringSession.state.in_((SessionState.ACTIVE.value, SessionState.FINALIZING.value)),
                ProctoringSession.quiz_attempt_id.is_(None),
            )
            .order_by(ProctoringSession.started_at.desc())
            .limit(1)
            .with_for_update()
        )
    ).scalar_one_or_none()
    if session is None:
        if await media_service.current_recording_policy(db, tenant_id=cast(UUID, user.tenant_id), quiz_id=quiz_id):
            raise HTTPException(status_code=409, detail="proctoring_recording_required")
        return None

    policy = await db.get(ProctoringPolicy, session.policy_id)
    if (
        policy is None or policy.tenant_id != session.tenant_id or policy.quiz_id != quiz_id
        or policy.mode not in ("camera", "dual")
    ):
        raise HTTPException(status_code=409, detail="proctoring_recording_policy_mismatch")
    if session.assignment_id is not None:
        assignment = await db.scalar(
            select(QuizAssignment.id).where(
                QuizAssignment.id == session.assignment_id,
                QuizAssignment.tenant_id == session.tenant_id,
                QuizAssignment.user_id == session.user_id,
                QuizAssignment.quiz_id == quiz_id,
            )
        )
        if assignment is None:
            raise HTTPException(status_code=409, detail="proctoring_recording_assignment_mismatch")
    return session


async def _finalize_proctoring_for_submit(
    db: AsyncSession, *, session: ProctoringSession, attempt: QuizAttempt
) -> None:
    """Bind the saved attempt even if the browser already finalized the camera."""

    from app.modules.media import service as media_service

    if session.enrollment_id is not None and session.enrollment_id != attempt.enrollment_id:
        raise HTTPException(status_code=409, detail="proctoring_recording_enrollment_mismatch")
    session.quiz_attempt_id = cast(UUID, attempt.id)
    if session.state == SessionState.FINALIZING.value:
        await db.flush()
    else:
        await media_service.finalize_session(db, session=session)
    try:
        from app.modules.media.tasks import assemble_track_task

        for camera in ("front", "side"):
            assemble_track_task.delay(str(session.id), str(session.tenant_id), camera)
    except Exception:  # noqa: BLE001 - assembly waits for the queue to recover
        logger.warning("media assembly was not enqueued for %s", session.id)


@router.post("/{quiz_id}/submit", response_model=QuizResultResponse)
async def submit_quiz(
    quiz_id: UUID,
    req: QuizSubmission,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """Submit quiz answers and get graded results."""
    quiz = await _require_quiz_access(db, quiz_id, user, active_only=True)
    variant = await _learner_variant(db, quiz, user)
    if req.variant_attempt_id is not None and variant is None:
        raise variant_conflict('variant_attempt_changed')
    recording = await _recording_for_submission(db, user=user, quiz_id=quiz_id)
    try:
        answers_dicts = [a.model_dump() for a in req.answers]
        result = await grade_quiz(
            db=db,
            quiz_id=quiz_id,
            user_id=user.id,
            tenant_id=user.tenant_id,
            answers=answers_dicts,
            time_spent_seconds=req.time_spent_seconds,
            variant=variant,
            variant_attempt_id=req.variant_attempt_id,
        )
        # The recording decides whether this attempt counts at all. With
        # proctoring the score is stored now, but the lesson and the assignment
        # move only after a reviewer confirms the recording.
        review_pending = recording is not None
        if recording is not None:
            await _finalize_proctoring_for_submit(db, session=recording, attempt=result["attempt"])
            db.add(ProctoringAttemptOutcome(
                quiz_attempt_id=result["attempt"].id, tenant_id=user.tenant_id, status="pending"
            ))
        evidence_event_id = None
        if not review_pending:
            if result["passed"]:
                from app.modules.progress.service import update_lesson_progress

                progress = await update_lesson_progress(
                    db,
                    user.id,
                    cast(UUID, quiz.lesson_id),
                    user.tenant_id,
                    completed=True,
                )
                if progress is None:
                    raise ValueError("Course enrollment is required before lesson completion")
            # Update quiz assignment status if exists
            try:
                from app.modules.quizzes.assignment_service import update_assignment_status

                await update_assignment_status(
                    db,
                    quiz_id,
                    user.id,
                    user.tenant_id,
                    result["attempt"].score_percent,
                    result["passed"],
                )
            except Exception:
                pass
            from app.modules.training_evidence.workflow import record_quiz_submission

            evidence_event = await record_quiz_submission(db, user=user, attempt=result["attempt"])
            evidence_event_id = evidence_event.id
        from app.modules.audit.service import log_action

        await log_action(
            db,
            user.tenant_id,
            "submit",
            "quiz_attempt",
            resource_id=result["attempt"].id,
            user_id=user.id,
            details={
                "quiz_id": str(quiz_id),
                "content_release_id": (
                    str(result["attempt"].content_release_id) if result["attempt"].content_release_id else None
                ),
                "evidence_sha256": result["attempt"].evidence_sha256,
                "score_percent": result["attempt"].score_percent,
                "passed": result["attempt"].passed,
            },
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        return QuizResultResponse(
            **result,
            training_evidence_event_id=evidence_event_id,
            review_pending=review_pending,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.post("/{quiz_id}/preview-submit", response_model=QuizPreviewResultResponse)
async def preview_submit_quiz(
    quiz_id: UUID,
    req: QuizSubmission,
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user: User = Depends(require_role("superadmin", "methodologist")),  # noqa: B008
) -> QuizPreviewResultResponse:
    """Score a tenant quiz for content review without learner-side persistence."""
    await _require_quiz_preview_access(db, quiz_id, user)
    try:
        scoring = await evaluate_quiz_submission(
            db=db,
            quiz_id=quiz_id,
            tenant_id=cast(UUID, user.tenant_id),
            answers=[answer.model_dump() for answer in req.answers],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return QuizPreviewResultResponse(
        quiz_id=quiz_id,
        score_percent=scoring.score_percent,
        total_points=scoring.total_points,
        earned_points=scoring.earned_points,
        passed=scoring.passed,
        graded_answers=scoring.graded_answers,
    )


@router.get("/{quiz_id}/attempts", response_model=list[QuizAttemptResponse])
async def list_attempts(
    quiz_id: UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """Get user's attempts for a quiz."""

    await _require_quiz_access(db, quiz_id, user)
    attempts = await get_user_attempts(db, quiz_id, user.id, user.tenant_id)
    pending = await _attempts_pending_review(
        db, user=user, quiz_id=quiz_id, attempt_ids=[cast(UUID, attempt.id) for attempt in attempts]
    )
    return [
        QuizAttemptResponse.model_validate(attempt).model_copy(
            update={"review_pending": attempt.id in pending}
        )
        for attempt in attempts
    ]


@router.get("/{quiz_id}/stats")
async def quiz_stats(
    quiz_id: UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_role("superadmin", "methodologist")),
):
    """Get quiz statistics (admin view)."""
    await _require_quiz_tenant(db, quiz_id, user.tenant_id)
    return await get_quiz_stats(db, quiz_id, user.tenant_id)


# ── CRUD: Quiz ──────────────────────────────────────────────


@router.post("", response_model=QuizResponse, status_code=201)
async def create_quiz(
    req: QuizCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Create a new quiz."""
    from uuid import uuid4

    quiz = Quiz(
        id=uuid4(),
        lesson_id=req.lesson_id,
        tenant_id=user.tenant_id,
        title=req.title,
        pass_score=req.pass_score,
        time_limit=req.time_limit,
        attempt_limit=req.attempt_limit,
        deferral_days=req.deferral_days,
        variant_config=req.variant_config.model_dump(mode="json") if req.variant_config else None,
    )
    db.add(quiz)
    await _validate_variant_config(db, cast(UUID, quiz.id), req.variant_config)
    await touch_course_by_lesson(db, req.lesson_id, user.tenant_id)
    await db.flush()
    await db.refresh(quiz)
    return await get_quiz_with_questions(db, quiz.id, user.tenant_id)


@router.post("/generate", response_model=QuizGenerateResponse)
async def generate_quiz(
    req: QuizGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """AI-generate a draft quiz from a lesson's content.

    Sync endpoint — the LLM answers in ~10s on Qwen self-hosted and
    ~5s on the DeepSeek fallback. We deliberately do NOT write to the
    DB; the methodologist reviews the draft in the UI and saves it with
    a follow-up POST /v1/quizzes in one click. This keeps the AI from
    silently publishing bad questions to employees.

    Tenant isolation: the lesson must belong to the caller's tenant,
    otherwise 404 (never 403 — see AGENTS.md).
    """
    from app.modules.lessons.models import Lesson

    if user.tenant_id is None:
        raise HTTPException(status_code=403, detail="Tenant context required")
    lesson = await db.get(Lesson, req.lesson_id)
    if not lesson or lesson.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Lesson not found")

    title = (lesson.title or "").strip() or "Урок без названия"
    content = (lesson.content or "").strip()

    try:
        draft = await build_quiz_draft(
            tenant_id=UUID(str(user.tenant_id)),
            lesson_title=title,
            lesson_content=content,
            num_questions=req.num_questions,
            difficulty=req.difficulty,
            language=req.language,
            guidance=req.guidance,
        )
    except RuntimeError as e:
        # 502 = upstream (LLM) error. Don't leak internals — the message
        # we set in ai.py is already user-safe.
        raise HTTPException(status_code=502, detail="AI assistant is unavailable, try again") from e

    if not draft["questions"]:
        raise HTTPException(
            status_code=502,
            detail="AI вернул пустой или нечитаемый ответ. Попробуйте ещё раз или упростите запрос.",
        )

    return QuizGenerateResponse(
        lesson_id=lesson.id,
        suggested_title=draft["suggested_title"],
        suggested_pass_score=draft["suggested_pass_score"],
        questions=draft["questions"],
        model_used=draft.get("model_used"),
        latency_ms=draft.get("latency_ms"),
    )


@router.post("/{quiz_id}/approve", response_model=QuizResponse)
async def approve_quiz_after_lesson_review(
    quiz_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Explicitly approve the existing quiz after reviewing changed lesson content."""
    quiz = await _require_quiz_tenant(db, quiz_id, user.tenant_id)
    quiz.review_status = "approved"
    quiz.reviewed_by = user.id
    quiz.reviewed_at = datetime.now(UTC)
    await db.flush()
    return await get_quiz_with_questions(db, quiz.id, user.tenant_id)


@router.post("/{quiz_id}/regenerate-draft", response_model=QuizGenerateResponse)
async def regenerate_quiz_draft(
    quiz_id: UUID,
    req: QuizGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    quiz = await _require_quiz_tenant(db, quiz_id, user.tenant_id)
    if req.lesson_id != quiz.lesson_id:
        raise HTTPException(status_code=400, detail="Draft lesson must match the quiz lesson")
    return await generate_quiz(req, db, user)


@router.put("/{quiz_id}", response_model=QuizResponse)
async def update_quiz(
    quiz_id: UUID,
    req: QuizUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Update quiz settings."""
    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    if req.title is not None:
        quiz.title = req.title
    if req.pass_score is not None:
        quiz.pass_score = req.pass_score
    if req.time_limit is not None:
        quiz.time_limit = req.time_limit
    if req.attempt_limit is not None:
        quiz.attempt_limit = req.attempt_limit
    if req.deferral_days is not None:
        cast(Any, quiz).deferral_days = req.deferral_days
    if "variant_config" in req.model_fields_set:
        cast(Any, quiz).variant_config = req.variant_config.model_dump(mode="json") if req.variant_config else None
        await _validate_variant_config(db, quiz_id, req.variant_config)
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    await db.flush()
    return await get_quiz_with_questions(db, quiz.id, user.tenant_id)


@router.delete("/{quiz_id}", status_code=204)
async def delete_quiz(
    quiz_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Delete a quiz and all its questions/choices."""
    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    lesson_id = getattr(quiz, "lesson_id", None)
    # Delete questions and choices first (cascade should handle, but be explicit)
    questions = await db.execute(select(Question).where(Question.quiz_id == quiz_id))
    for q in questions.scalars().all():
        choices = await db.execute(select(QuizChoice).where(QuizChoice.question_id == q.id))
        for c in choices.scalars().all():
            await db.delete(c)
        await db.delete(q)
    await db.delete(quiz)
    await touch_course_by_lesson(db, lesson_id, user.tenant_id)


# ── CRUD: Questions ─────────────────────────────────────────


def _validate_ordering_steps(choices: list[QuizChoiceCreate] | list[QuizChoiceUpsert]) -> None:
    steps = {choice.text.strip().casefold() for choice in choices}
    if not 2 <= len(choices) <= 50 or "" in steps or len(steps) != len(choices):
        raise HTTPException(status_code=422, detail="Ordering requires 2 to 50 distinct steps")


def _validate_structured_choices(
    question_type: str, choices: list[QuizChoiceCreate] | list[QuizChoiceUpsert],
) -> None:
    if question_type == "ordering":
        _validate_ordering_steps(choices)
    if question_type == MATCHING_PAIRS:
        try:
            validate_pair_labels(choice.text for choice in choices)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/{quiz_id}/questions", response_model=QuizResponse, status_code=201)
async def create_question(
    quiz_id: UUID,
    req: QuestionCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Add a question to a quiz with optional choices."""
    from uuid import uuid4

    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    structured = req.type in {"ordering", MATCHING_PAIRS}
    _validate_structured_choices(req.type, req.choices)
    question = Question(
        id=uuid4(),
        quiz_id=quiz_id,
        text=req.text,
        type=req.type,
        points=req.points,
        explanation=req.explanation,
        order_index=req.order_index,
        pool_group=req.pool_group,
    )
    db.add(question)
    await db.flush()
    for ci, choice_req in enumerate(req.choices):
        choice = QuizChoice(
            id=uuid4(),
            question_id=question.id,
            text=choice_req.text,
            is_correct=choice_req.is_correct and not structured,
            order_index=ci if structured else (choice_req.order_index or ci),
        )
        db.add(choice)
    await db.flush()
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    return await get_quiz_with_questions(db, quiz_id, user.tenant_id)


@router.put("/{quiz_id}/questions/{question_id}", response_model=QuizResponse)
async def update_question(
    quiz_id: UUID,
    question_id: UUID,
    req: QuestionUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Update a question's properties."""
    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    question = await db.get(Question, question_id)
    if not question or question.quiz_id != quiz_id:
        raise HTTPException(status_code=404, detail="Question not found")
    next_type = req.type or cast(str, question.type)
    structured = next_type in {"ordering", MATCHING_PAIRS}
    if next_type != question.type and (structured or question.type in {"ordering", MATCHING_PAIRS}):
        if req.choices is None:
            raise HTTPException(status_code=422, detail="Supply the choices when changing the question type")
    if req.choices is not None:
        _validate_structured_choices(next_type, req.choices)
    if {"text", "type", "explanation", "choices"} & req.model_fields_set:
        _invalidate_question_source_quote(question)
    if req.text is not None:
        question.text = req.text
    if req.type is not None:
        question.type = req.type
    if req.points is not None:
        question.points = req.points
    if "explanation" in req.model_fields_set:
        question.explanation = req.explanation
    if req.order_index is not None:
        question.order_index = req.order_index
    if "pool_group" in req.model_fields_set:
        cast(Any, question).pool_group = req.pool_group
    if req.choices is not None:
        from uuid import uuid4

        if len(req.choices) < 2:
            raise HTTPException(
                status_code=422,
                detail="Question must have at least two choices",
            )
        if not structured and not any(choice.is_correct for choice in req.choices):
            raise HTTPException(
                status_code=422,
                detail="Question must have at least one correct choice",
            )
        supplied_choice_ids = [choice.id for choice in req.choices if choice.id is not None]
        if len(supplied_choice_ids) != len(set(supplied_choice_ids)):
            raise HTTPException(status_code=422, detail="Choice IDs must be unique")

        existing_choices_result = await db.execute(select(QuizChoice).where(QuizChoice.question_id == question_id))
        existing_choices = {choice.id: choice for choice in existing_choices_result.scalars().all()}
        retained_choice_ids = set()
        for index, choice_req in enumerate(req.choices):
            if choice_req.id is not None:
                choice = existing_choices.get(choice_req.id)
                if choice is None:
                    raise HTTPException(
                        status_code=422,
                        detail="Choice does not belong to this question",
                    )
                choice.text = choice_req.text
                choice.is_correct = choice_req.is_correct and not structured
                choice.order_index = index if structured else choice_req.order_index
                retained_choice_ids.add(choice.id)
            else:
                db.add(
                    QuizChoice(
                        id=uuid4(),
                        question_id=question_id,
                        text=choice_req.text,
                        is_correct=choice_req.is_correct and not structured,
                        order_index=index if structured else choice_req.order_index,
                    )
                )
        for choice_id, choice in existing_choices.items():
            if choice_id not in retained_choice_ids:
                await db.delete(choice)
    await db.flush()
    if quiz.variant_config:
        await _validate_variant_config(db, quiz_id, VariantConfig.model_validate(quiz.variant_config))
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    return await get_quiz_with_questions(db, quiz_id, user.tenant_id)


@router.delete("/{quiz_id}/questions/{question_id}", response_model=QuizResponse)
async def delete_question(
    quiz_id: UUID,
    question_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Delete a question and its choices."""
    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    question = await db.get(Question, question_id)
    if not question or question.quiz_id != quiz_id:
        raise HTTPException(status_code=404, detail="Question not found")
    choices = await db.execute(select(QuizChoice).where(QuizChoice.question_id == question_id))
    for c in choices.scalars().all():
        await db.delete(c)
    await db.delete(question)
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    await db.flush()
    return await get_quiz_with_questions(db, quiz_id, user.tenant_id)


# ── CRUD: Choices ───────────────────────────────────────────


@router.post("/{quiz_id}/questions/{question_id}/choices", response_model=QuizResponse, status_code=201)
async def create_choice(
    quiz_id: UUID,
    question_id: UUID,
    req: QuizChoiceCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Add a choice to a question."""
    from uuid import uuid4

    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    question = await db.get(Question, question_id)
    if not question or question.quiz_id != quiz_id:
        raise HTTPException(status_code=404, detail="Question not found")
    if question.type in {"ordering", MATCHING_PAIRS}:
        raise HTTPException(status_code=422, detail="Edit structured choices through the question")
    _invalidate_question_source_quote(question)
    choice = QuizChoice(
        id=uuid4(),
        question_id=question_id,
        text=req.text,
        is_correct=req.is_correct,
        order_index=req.order_index,
    )
    db.add(choice)
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    await db.flush()
    return await get_quiz_with_questions(db, quiz_id, user.tenant_id)


@router.put("/{quiz_id}/questions/{question_id}/choices/{choice_id}", response_model=QuizResponse)
async def update_choice(
    quiz_id: UUID,
    question_id: UUID,
    choice_id: UUID,
    req: QuizChoiceUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Update a choice."""
    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    question = await db.get(Question, question_id)
    if not question or question.quiz_id != quiz_id:
        raise HTTPException(status_code=404, detail="Question not found")
    choice = await db.get(QuizChoice, choice_id)
    if not choice or choice.question_id != question_id:
        raise HTTPException(status_code=404, detail="Choice not found")
    if question.type in {"ordering", MATCHING_PAIRS}:
        raise HTTPException(status_code=422, detail="Edit structured choices through the question")
    if req.text is not None or req.is_correct is not None:
        _invalidate_question_source_quote(question)
    if req.text is not None:
        choice.text = req.text
    if req.is_correct is not None:
        choice.is_correct = req.is_correct
    if req.order_index is not None:
        choice.order_index = req.order_index
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    await db.flush()
    return await get_quiz_with_questions(db, quiz_id, user.tenant_id)


@router.delete("/{quiz_id}/questions/{question_id}/choices/{choice_id}", response_model=QuizResponse)
async def delete_choice(
    quiz_id: UUID,
    question_id: UUID,
    choice_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Delete a choice."""
    quiz = await db.get(Quiz, quiz_id)
    if not quiz or quiz.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Quiz not found")
    await _ensure_quiz_has_no_attempts(db, quiz_id, user.tenant_id)
    question = await db.get(Question, question_id)
    if not question or question.quiz_id != quiz_id:
        raise HTTPException(status_code=404, detail="Question not found")
    choice = await db.get(QuizChoice, choice_id)
    if not choice or choice.question_id != question_id:
        raise HTTPException(status_code=404, detail="Choice not found")
    if question.type in {"ordering", MATCHING_PAIRS}:
        raise HTTPException(status_code=422, detail="Edit structured choices through the question")
    _invalidate_question_source_quote(question)
    await db.delete(choice)
    await touch_course_by_lesson(db, getattr(quiz, "lesson_id", None), user.tenant_id)
    await db.flush()
    return await get_quiz_with_questions(db, quiz_id, user.tenant_id)
