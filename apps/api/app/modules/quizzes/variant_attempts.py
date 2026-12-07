from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import Text, func, literal_column, select
from sqlalchemy import cast as sql_cast
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select
from sqlalchemy.sql.elements import ColumnElement

from app.models.courses import Course
from app.models.enrollment import Enrollment
from app.modules.courses.release_models import ContentRelease
from app.modules.courses.release_service import canonical_json_sha256
from app.modules.enrollments.context import current_enrollment
from app.modules.lessons.models import Lesson, Module
from app.modules.proctoring.models import ProctoringAttemptOutcome
from app.modules.quizzes.matching import MATCHING_PAIRS
from app.modules.quizzes.models import Quiz, QuizAttempt, QuizVariantAttempt
from app.modules.quizzes.variant_selection import select_question_variant


@dataclass(frozen=True)
class ReleasedQuizVariant:
    course: Course
    enrollment: Enrollment
    release_id: UUID
    bank: dict[str, Any]


def variant_conflict(code: str) -> HTTPException:
    return HTTPException(409, detail={'code': code})


async def resolve_released_variant(
    db: AsyncSession, quiz: Quiz, tenant_id: UUID, user_id: UUID,
    *, access_enrollment_id: UUID | None = None,
) -> ReleasedQuizVariant | None:
    course = await db.scalar(select(Course).join(Module, Module.course_id == Course.id)
        .join(Lesson, Lesson.module_id == Module.id).where(Lesson.id == quiz.lesson_id,
            Course.tenant_id == tenant_id, Module.tenant_id == tenant_id, Lesson.tenant_id == tenant_id))
    if course is None:
        return None
    if access_enrollment_id is None:
        enrollment = await current_enrollment(
            db, tenant_id=tenant_id, user_id=user_id, course_id=cast(UUID, course.id)
        )
    else:
        enrollment = await db.scalar(select(Enrollment).where(
            Enrollment.id == access_enrollment_id, Enrollment.tenant_id == tenant_id,
            Enrollment.user_id == user_id, Enrollment.course_id == course.id,
        ))
    if enrollment is None:
        return None
    release_id = cast(UUID | None, enrollment.content_release_id or course.current_release_id)
    if release_id is None:
        return None
    bank = await db.scalar(select(func.jsonb_path_query_first(
        ContentRelease.snapshot,
        literal_column("'$.modules[*].lessons[*].quizzes[*] ? (@.id == $quiz_id)'::jsonpath"),
        func.jsonb_build_object(sql_cast('quiz_id', Text), sql_cast(str(quiz.id), Text)),
    )).where(ContentRelease.id == release_id, ContentRelease.course_id == course.id,
             ContentRelease.tenant_id == tenant_id))
    if not isinstance(bank, dict) or not bank.get('variant_config'):
        return None
    return ReleasedQuizVariant(course, enrollment, release_id, bank)


async def _locked_variant(db: AsyncSession, context: ReleasedQuizVariant, *, allow_pin: bool) -> int:
    enrollment = await db.scalar(select(Enrollment).where(
        Enrollment.id == context.enrollment.id,
        Enrollment.tenant_id == context.enrollment.tenant_id,
        Enrollment.user_id == context.enrollment.user_id,
        Enrollment.course_id == context.course.id,
    ).with_for_update().execution_options(populate_existing=True))
    if enrollment is None or enrollment.status not in ('enrolled', 'in_progress', 'completed'):
        raise variant_conflict('variant_assignment_changed')
    if allow_pin and enrollment.content_release_id is None:
        enrollment.content_release_id = context.release_id
        await db.flush()
    if enrollment.content_release_id != context.release_id:
        raise variant_conflict('variant_assignment_changed')
    number, used = await _variant_attempt_position(db, context)
    if used >= context.bank['attempt_limit']:
        raise variant_conflict('variant_attempt_limit_reached')
    return number


def consumes_attempt_budget() -> ColumnElement[bool]:
    return ~select(ProctoringAttemptOutcome.quiz_attempt_id).where(
        ProctoringAttemptOutcome.quiz_attempt_id == QuizAttempt.id,
        ProctoringAttemptOutcome.tenant_id == QuizAttempt.tenant_id,
        ProctoringAttemptOutcome.status == 'technical_failure',
    ).exists()


async def _variant_attempt_position(db: AsyncSession, context: ReleasedQuizVariant) -> tuple[int, int]:
    enrollment = context.enrollment
    result = await db.execute(select(
        func.count(QuizAttempt.id), func.count(QuizAttempt.id).filter(consumes_attempt_budget()),
    ).where(
        QuizAttempt.tenant_id == enrollment.tenant_id, QuizAttempt.enrollment_id == enrollment.id,
        QuizAttempt.user_id == enrollment.user_id, QuizAttempt.quiz_id == UUID(context.bank['id']),
    ))
    submitted, used = result.one()
    return int(submitted) + 1, int(used)


def _selection_row(context: ReleasedQuizVariant, number: int) -> Select[tuple[QuizVariantAttempt]]:
    return select(QuizVariantAttempt).where(
        QuizVariantAttempt.tenant_id == context.enrollment.tenant_id,
        QuizVariantAttempt.enrollment_id == context.enrollment.id,
        QuizVariantAttempt.user_id == context.enrollment.user_id,
        QuizVariantAttempt.quiz_id == UUID(context.bank['id']),
        QuizVariantAttempt.content_release_id == context.release_id,
        QuizVariantAttempt.attempt_number == number,
    )


async def active_variant_selection(db: AsyncSession, context: ReleasedQuizVariant) -> QuizVariantAttempt | None:
    if context.enrollment.content_release_id != context.release_id:
        return None
    number, used = await _variant_attempt_position(db, context)
    if used >= context.bank['attempt_limit']:
        return None
    return cast(QuizVariantAttempt | None, await db.scalar(_selection_row(context, number)))


def selected_questions(context: ReleasedQuizVariant, selection: QuizVariantAttempt) -> list[dict[str, Any]]:
    selection_data = cast(dict[str, Any], selection.selection)
    if canonical_json_sha256(selection_data) != selection.selection_sha256:
        raise variant_conflict('variant_selection_invalid')
    questions = {question['id']: question for question in context.bank['questions']}
    ids = selection_data.get('question_ids', [])
    orders = selection_data.get('choice_orders', {})
    if (not ids or len(ids) != len(set(ids)) or not set(ids) <= questions.keys()
            or set(orders) != set(ids) or any(sorted(orders[id_]) != sorted(
                choice['id'] for choice in questions[id_]['choices']) for id_ in ids)):
        raise variant_conflict('variant_selection_invalid')
    return [questions[id_] for id_ in ids]


async def start_variant_selection(db: AsyncSession, context: ReleasedQuizVariant) -> QuizVariantAttempt:
    number = await _locked_variant(db, context, allow_pin=True)
    existing = await db.scalar(_selection_row(context, number))
    if existing is not None:
        selected_questions(context, existing)
        return existing
    prior = await db.scalar(_selection_row(context, number - 1)) if number > 1 else None
    previous_ids = [question['id'] for question in selected_questions(context, prior)] if prior else None
    seed = {'quiz': context.bank['id'], 'enrollment': str(context.enrollment.id), 'attempt': number}
    try:
        questions = select_question_variant(context.bank['questions'], context.bank['variant_config'], seed, previous_ids)
    except ValueError as exc:
        raise variant_conflict('variant_selection_invalid') from exc
    orders = {
        question['id']: sorted((choice['id'] for choice in question['choices']), key=lambda id_: canonical_json_sha256({
            'seed': seed, 'question': question['id'], 'choice': id_,
        })) for question in questions
    }
    selection = {'question_ids': [question['id'] for question in questions], 'choice_orders': orders}
    attempt = QuizVariantAttempt(tenant_id=context.enrollment.tenant_id, quiz_id=UUID(context.bank['id']),
        enrollment_id=context.enrollment.id, content_release_id=context.release_id,
        user_id=context.enrollment.user_id, attempt_number=number, selection=selection,
        selection_sha256=canonical_json_sha256(selection))
    db.add(attempt)
    await db.flush()
    return attempt


async def load_variant_submission(db: AsyncSession, context: ReleasedQuizVariant, attempt_id: UUID | None) -> QuizVariantAttempt:
    if attempt_id is None:
        raise variant_conflict('variant_start_required')
    number = await _locked_variant(db, context, allow_pin=False)
    attempt = cast(
        QuizVariantAttempt | None,
        await db.scalar(_selection_row(context, number).where(QuizVariantAttempt.id == attempt_id)),
    )
    if attempt is None:
        raise variant_conflict('variant_attempt_changed')
    started = cast(datetime, attempt.created_at)
    if started > datetime.now(UTC):
        raise variant_conflict('variant_selection_invalid')
    return attempt


def public_variant_questions(context: ReleasedQuizVariant, selection: QuizVariantAttempt) -> list[dict[str, Any]]:
    public = []
    for question in selected_questions(context, selection):
        choices = {item['id']: item for item in question['choices']}
        sides = {item['id']: 'left' if index % 2 == 0 else 'right' for index, item in enumerate(question['choices'])}
        public.append({key: question[key] for key in ('id', 'text', 'type', 'points', 'order_index')} | {
            'choices': [{'id': id_, 'text': choices[id_]['text'], 'order_index': index} | (
                {'match_side': sides[id_]} if question['type'] == MATCHING_PAIRS else {}
            ) for index, id_ in enumerate(selection.selection['choice_orders'][question['id']])],
        })
    return public
