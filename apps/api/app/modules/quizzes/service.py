"""Quiz service — grading and attempt management"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, cast
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.courses.release_service import canonical_json_sha256, ensure_course_release
from app.modules.enrollments.context import current_enrollment, scoped_enrollment_id
from app.modules.quizzes.matching import MATCHING_PAIRS, normalize_pair_answer, pair_key
from app.modules.quizzes.models import Question, Quiz, QuizAttempt, QuizChoice
from app.modules.quizzes.variant_attempts import (
    ReleasedQuizVariant,
    consumes_attempt_budget,
    load_variant_submission,
    selected_questions,
)


@dataclass(frozen=True)
class QuizScoringResult:
    """Server-derived quiz score with no learner or evidence persistence."""

    score_percent: int
    total_points: int
    earned_points: int
    passed: bool
    graded_answers: list[dict[str, Any]]
    quiz: Quiz | None = None
    questions: list[Question] | None = None
    choices_by_question: dict[UUID, list[QuizChoice]] | None = None


async def get_quiz_with_questions(
    db: AsyncSession,
    quiz_id: UUID,
    tenant_id: UUID,
    *,
    include_correct_answers: bool = True,
    include_explanations: bool = True,
):
    """Get quiz with all questions and choices (single quiz).

    Convenience wrapper around get_quizzes_with_questions for the common
    single-quiz case. Returns the first item from the batched call, or
    None if no quiz matches.
    """
    results = await get_quizzes_with_questions(
        db,
        [quiz_id],
        tenant_id,
        include_correct_answers=include_correct_answers,
        include_explanations=include_explanations,
    )
    return results[0] if results else None


async def get_quizzes_with_questions(
    db: AsyncSession,
    quiz_ids: Iterable[UUID],
    tenant_id: UUID,
    *,
    include_correct_answers: bool = True,
    include_explanations: bool = True,
) -> list[dict]:
    """Fetch many quizzes (with their questions+choices) in 3 batched queries.

    Replaces the per-quiz N+1 pattern of calling get_quiz_with_questions()
    in a loop. Three queries total, regardless of quiz count:
      1. SELECT quizzes WHERE id IN (...) AND tenant_id = ?
      2. SELECT questions WHERE quiz_id IN (...) ORDER BY order_index
      3. SELECT quiz_choices WHERE question_id IN (...) ORDER BY order_index

    Returns a list of quiz dicts in the same shape as
    get_quiz_with_questions(), in the order the quizzes came back from
    the first query. Empty input → empty list.
    """
    quiz_ids = list(quiz_ids)
    if not quiz_ids:
        return []

    # Query 1 — quizzes, scoped to tenant.
    quizzes_result = await db.execute(
        select(Quiz).where(
            Quiz.id.in_(quiz_ids),
            Quiz.tenant_id == tenant_id,
        )
    )
    quizzes = quizzes_result.scalars().all()
    if not quizzes:
        return []

    valid_quiz_ids = [q.id for q in quizzes]

    # Query 2 — all questions across these quizzes, ordered.
    questions_result = await db.execute(
        # tenant-gate: allow - ids come only from the tenant-scoped Quiz query above.
        select(Question)
        .where(
            Question.quiz_id.in_(valid_quiz_ids),
        )
        .order_by(Question.quiz_id, Question.order_index)
    )
    questions = questions_result.scalars().all()

    # Query 3 — all choices for those questions, ordered.
    question_ids = [q.id for q in questions]
    choices_by_qid: dict[UUID, list[QuizChoice]] = {qid: [] for qid in question_ids}
    if question_ids:
        choices_result = await db.execute(
            select(QuizChoice)
            .where(QuizChoice.question_id.in_(question_ids))
            .order_by(QuizChoice.question_id, QuizChoice.order_index)
        )
        for c in choices_result.scalars().all():
            choices_by_qid.setdefault(c.question_id, []).append(c)

    # Assemble in Python — one pass over quizzes, one over questions.
    questions_by_quiz: dict[UUID, list[Question]] = {qid: [] for qid in valid_quiz_ids}
    for q in questions:
        questions_by_quiz.setdefault(q.quiz_id, []).append(q)

    out: list[dict] = []
    for quiz in quizzes:
        out.append(
            {
                "id": quiz.id,
                "lesson_id": quiz.lesson_id,
                "title": quiz.title,
                "pass_score": quiz.pass_score,
                "time_limit": quiz.time_limit,
                "attempt_limit": quiz.attempt_limit,
                "deferral_days": quiz.deferral_days,
                "review_status": quiz.review_status,
                "variant_config": quiz.variant_config if include_correct_answers else None,
                "questions": [
                    {
                        "id": q.id,
                        "text": q.text,
                        "type": q.type,
                        "points": q.points,
                        "explanation": q.explanation if include_explanations else None,
                        "source_quote": q.source_quote if include_explanations else None,
                        "order_index": q.order_index,
                        "pool_group": q.pool_group if include_correct_answers else None,
                        "choices": _serialize_choices(
                            choices_by_qid.get(q.id, []),
                            hide_order=q.type in {"ordering", MATCHING_PAIRS} and not include_correct_answers,
                            matching=q.type == MATCHING_PAIRS,
                            include_correct_answers=include_correct_answers,
                        ),
                    }
                    for q in questions_by_quiz.get(quiz.id, [])
                ],
            }
        )
    return out


def _serialize_choices(
    choices: list[QuizChoice], *, hide_order: bool, include_correct_answers: bool, matching: bool = False,
) -> list[dict[str, Any]]:
    sides = {choice.id: ("right" if index % 2 else "left") for index, choice in enumerate(choices)} if matching else {}
    if hide_order:
        choices = sorted(choices, key=lambda choice: str(choice.id))
    return [
        {
            "id": choice.id,
            "text": choice.text,
            "order_index": index if hide_order else choice.order_index,
            "is_correct": choice.is_correct if include_correct_answers else False,
            **({"match_side": sides[choice.id]} if matching else {}),
        }
        for index, choice in enumerate(choices)
    ]


async def _is_quiz_expired(db: AsyncSession, quiz: Quiz, user_id: UUID, tenant_id: UUID) -> bool:
    """Return True if deferral window expired (no lesson completion in time).

    If user never completed the lesson, deferral hasn't started — quiz is NOT
    considered expired (methodologist may have shared quiz without forced progression).
    """
    from app.models.progress import Progress
    from app.modules.lessons.models import Lesson, Module

    course_id = await db.scalar(
        select(Module.course_id).join(Lesson, Lesson.module_id == Module.id).where(Lesson.id == quiz.lesson_id)
    )
    enrollment = (
        await current_enrollment(db, tenant_id=tenant_id, user_id=user_id, course_id=course_id) if course_id else None
    )
    progress_enrollment_id = scoped_enrollment_id(enrollment)

    progress_result = await db.execute(
        select(Progress).where(
            Progress.user_id == user_id,
            Progress.lesson_id == quiz.lesson_id,
            Progress.tenant_id == tenant_id,
            Progress.enrollment_id == progress_enrollment_id,
        )
    )
    progress = progress_result.scalar_one_or_none()
    if not progress or not progress.completed_at:
        return False
    deadline = progress.completed_at + timedelta(days=quiz.deferral_days)
    return datetime.now(UTC) > deadline


async def evaluate_quiz_submission(
    db: AsyncSession,
    quiz_id: UUID,
    tenant_id: UUID,
    answers: list[dict[str, Any]],
) -> QuizScoringResult:
    """Validate and score a complete tenant quiz without creating learner state."""
    quiz = await db.scalar(select(Quiz).where(Quiz.id == quiz_id, Quiz.tenant_id == tenant_id))
    if not quiz:
        raise ValueError("Quiz not found")

    questions = list(
        (
            await db.execute(
                select(Question)
                .join(Quiz, Quiz.id == Question.quiz_id)
                .where(Question.quiz_id == quiz_id, Quiz.tenant_id == tenant_id)
                .order_by(Question.order_index, Question.id)
            )
        )
        .scalars()
        .all()
    )
    if not questions:
        raise ValueError("Quiz has no questions")

    expected_question_ids = {cast(UUID, question.id) for question in questions}
    normalized_answers = _normalize_quiz_answers(expected_question_ids, answers)

    all_choices = (
        (
            await db.execute(
                select(QuizChoice)
                .join(Question, Question.id == QuizChoice.question_id)
                .join(Quiz, Quiz.id == Question.quiz_id)
                .where(
                    QuizChoice.question_id.in_(expected_question_ids),
                    Question.quiz_id == quiz_id,
                    Quiz.tenant_id == tenant_id,
                )
                .order_by(QuizChoice.question_id, QuizChoice.order_index, QuizChoice.id)
            )
        )
        .scalars()
        .all()
    )
    choices_by_question: dict[UUID, list[QuizChoice]] = {question_id: [] for question_id in expected_question_ids}
    for choice in all_choices:
        choices_by_question.setdefault(cast(UUID, choice.question_id), []).append(choice)

    return _score_question_bank(quiz, questions, choices_by_question, normalized_answers)


def _normalize_quiz_answers(
    expected_question_ids: set[UUID], answers: list[dict[str, Any]],
) -> dict[UUID, list[UUID]]:
    submitted_question_ids: list[UUID] = []
    normalized_answers: dict[UUID, list[UUID]] = {}
    for answer in answers:
        try:
            question_id = UUID(str(answer.get("question_id")))
            selected_ids = [UUID(str(choice_id)) for choice_id in answer.get("selected_choice_ids", [])]
        except (TypeError, ValueError) as exc:
            raise ValueError("Quiz submission contains an invalid identifier") from exc
        if question_id in normalized_answers:
            raise ValueError("Each quiz question must be answered exactly once")
        if len(selected_ids) != len(set(selected_ids)):
            raise ValueError("A choice cannot be selected more than once")
        submitted_question_ids.append(question_id)
        normalized_answers[question_id] = selected_ids

    if set(submitted_question_ids) != expected_question_ids:
        missing = len(expected_question_ids - set(submitted_question_ids))
        unknown = len(set(submitted_question_ids) - expected_question_ids)
        raise ValueError(f"Submit every quiz question exactly once (missing={missing}, unknown={unknown})")

    return normalized_answers


def _score_question_bank(
    quiz: Quiz, questions: list[Question], choices_by_question: dict[UUID, list[QuizChoice]],
    normalized_answers: dict[UUID, list[UUID]],
) -> QuizScoringResult:
    total_points = 0
    earned_points = 0
    graded_answers: list[dict[str, Any]] = []
    for question in questions:
        question_id = cast(UUID, question.id)
        question_points = cast(int, question.points)
        selected_ids = normalized_answers[question_id]
        total_points += question_points
        question_choices = choices_by_question.get(question_id, [])
        valid_choice_ids = {cast(UUID, choice.id) for choice in question_choices}
        selected_set = set(selected_ids)
        if not selected_set.issubset(valid_choice_ids):
            raise ValueError("A selected choice does not belong to its question")
        if cast(str, question.type) == "ordering":
            correct_order = [cast(UUID, choice.id) for choice in question_choices]
            if len(correct_order) < 2:
                raise ValueError("Quiz contains a question without a valid answer key")
            if selected_set and selected_set != valid_choice_ids:
                raise ValueError("An ordering answer must include all steps exactly once")
            is_correct = selected_ids == correct_order
            selected_response = [str(choice_id) for choice_id in selected_ids]
            correct_response = [str(choice_id) for choice_id in correct_order]
        elif cast(str, question.type) == MATCHING_PAIRS:
            correct_response = [str(choice.id) for choice in question_choices]
            if len(correct_response) < 4 or len(correct_response) % 2:
                raise ValueError("Quiz contains a question without a valid matching key")
            selected_response = normalize_pair_answer(
                correct_response, [str(choice_id) for choice_id in selected_ids], complete=bool(selected_ids),
            )
            is_correct = pair_key(selected_response) == pair_key(correct_response)
        else:
            correct_ids = {cast(UUID, choice.id) for choice in question_choices if cast(bool, choice.is_correct)}
            if not correct_ids:
                raise ValueError("Quiz contains a question without a valid answer key")
            is_correct = correct_ids == selected_set
            selected_response = sorted(str(choice_id) for choice_id in selected_set)
            correct_response = sorted(str(choice_id) for choice_id in correct_ids)
        if is_correct:
            earned_points += question_points
        graded_answers.append(
            {
                "question_id": str(question_id),
                "selected_choice_ids": selected_response,
                "correct_choice_ids": correct_response,
                "is_correct": is_correct,
                "points_earned": question_points if is_correct else 0,
                "points_possible": question_points,
            }
        )

    score_percent = round((earned_points / total_points * 100) if total_points > 0 else 0)
    return QuizScoringResult(
        score_percent=score_percent,
        total_points=total_points,
        earned_points=earned_points,
        passed=score_percent >= cast(int, quiz.pass_score),
        graded_answers=graded_answers,
        quiz=quiz,
        questions=questions,
        choices_by_question=choices_by_question,
    )


def score_released_variant(
    bank: dict[str, Any], questions: list[dict[str, Any]], answers: list[dict[str, Any]],
) -> QuizScoringResult:
    quiz = Quiz(id=UUID(bank['id']), pass_score=bank['pass_score'], title=bank['title'],
                time_limit=bank['time_limit'], attempt_limit=bank['attempt_limit'], deferral_days=bank['deferral_days'])
    items = [Question(id=UUID(row['id']), text=row['text'], type=row['type'], points=row['points'],
                      explanation=row.get('explanation'), order_index=row['order_index']) for row in questions]
    choices = {
        UUID(row['id']): [QuizChoice(id=UUID(choice['id']), text=choice['text'],
                          is_correct=choice['is_correct'], order_index=choice['order_index'])
                         for choice in row['choices']]
        for row in questions
    }
    normalized = _normalize_quiz_answers(set(choices), answers)
    return _score_question_bank(quiz, items, choices, normalized)


async def grade_quiz(
    db: AsyncSession,
    quiz_id: UUID,
    user_id: UUID,
    tenant_id: UUID,
    answers: list[dict[str, Any]],
    time_spent_seconds: int | None = None,
    *,
    variant: ReleasedQuizVariant | None = None,
    variant_attempt_id: UUID | None = None,
) -> dict[str, Any]:
    """Grade one complete, tenant-scoped quiz submission and preserve evidence."""
    quiz = await db.scalar(select(Quiz).where(Quiz.id == quiz_id, Quiz.tenant_id == tenant_id))
    if not quiz:
        raise ValueError("Quiz not found")

    # Enforce deferral window
    if await _is_quiz_expired(db, quiz, user_id, tenant_id):
        raise ValueError(
            f"Quiz deferral window expired ({quiz.deferral_days} days). " "Contact your methodologist to re-open."
        )

    variant_attempt = await load_variant_submission(db, variant, variant_attempt_id) if variant else None
    if variant is not None and variant_attempt is not None:
        scoring = score_released_variant(variant.bank, selected_questions(variant, variant_attempt), answers)
    else:
        scoring = await evaluate_quiz_submission(db, quiz_id, tenant_id, answers)
    quiz_settings = scoring.quiz or quiz
    questions = scoring.questions or []
    choices_by_question = scoring.choices_by_question or {}
    score_percent = scoring.score_percent
    total_points = scoring.total_points
    earned_points = scoring.earned_points
    passed = scoring.passed
    graded_answers = scoring.graded_answers

    from app.modules.courses.models import Course
    from app.modules.courses.release_models import ContentRelease
    from app.modules.lessons.models import Lesson, Module

    course = variant.course if variant else await db.scalar(
        select(Course)
        .join(Module, Module.course_id == Course.id)
        .join(Lesson, Lesson.module_id == Module.id)
        .where(
            Lesson.id == quiz.lesson_id,
            Course.tenant_id == tenant_id,
            Module.tenant_id == tenant_id,
            Lesson.tenant_id == tenant_id,
        )
    )
    if not course:
        raise ValueError("Quiz course not found")
    from app.modules.enrollments.context import current_enrollment

    enrollment = variant.enrollment if variant else await current_enrollment(db, tenant_id=tenant_id, user_id=user_id, course_id=course.id)
    if enrollment is None:
        raise ValueError("Course enrollment is required before quiz submission")

    attempt_count = (
        await db.scalar(
            select(func.count(QuizAttempt.id)).where(
                QuizAttempt.quiz_id == quiz_id,
                QuizAttempt.user_id == user_id,
                QuizAttempt.tenant_id == tenant_id,
                QuizAttempt.enrollment_id == enrollment.id,
                consumes_attempt_budget(),
            )
        )
        or 0
    )
    if attempt_count >= quiz_settings.attempt_limit:
        raise ValueError(f"Attempt limit reached ({quiz_settings.attempt_limit})")

    if enrollment.content_release_id is None:
        release = await ensure_course_release(db, course)
        enrollment.content_release_id = release.id
        await db.flush()

    content_release_id = enrollment.content_release_id
    release_sha256 = None
    if content_release_id:
        release_sha256 = await db.scalar(
            select(ContentRelease.snapshot_sha256).where(
                ContentRelease.id == content_release_id,
                ContentRelease.course_id == course.id,
                ContentRelease.tenant_id == tenant_id,
            )
        )
        if not release_sha256:
            raise ValueError("Course release evidence is inconsistent")

    completed_at = datetime.now(UTC)
    started_at = variant_attempt.created_at if variant_attempt is not None else completed_at
    if variant_attempt is not None:
        time_spent_seconds = max(0, int((completed_at - started_at).total_seconds()))
    attempt_id = uuid4()
    evidence_snapshot = {
        "schema_version": 1,
        "attempt": {
            "id": str(attempt_id),
            "tenant_id": str(tenant_id),
            "user_id": str(user_id),
            "enrollment_id": str(enrollment.id) if enrollment else None,
            "course_id": str(course.id),
            "content_release_id": (str(content_release_id) if content_release_id else None),
            "content_release_sha256": release_sha256,
            "quiz_id": str(quiz.id),
            "started_at": started_at.isoformat(),
            "completed_at": completed_at.isoformat(),
            "time_spent_seconds": time_spent_seconds,
            "score_percent": score_percent,
            "total_points": total_points,
            "earned_points": earned_points,
            "passed": passed,
        },
        "quiz": {
            "id": str(quiz.id),
            "title": quiz_settings.title,
            "pass_score": quiz_settings.pass_score,
            "time_limit": quiz_settings.time_limit,
            "attempt_limit": quiz_settings.attempt_limit,
            "deferral_days": quiz_settings.deferral_days,
            "questions": [
                {
                    "id": str(question.id),
                    "text": question.text,
                    "type": question.type,
                    "points": question.points,
                    "explanation": question.explanation,
                    "order_index": question.order_index,
                    "choices": [
                        {
                            "id": str(choice.id),
                            "text": choice.text,
                            "is_correct": bool(choice.is_correct),
                            "order_index": choice.order_index,
                        }
                        for choice in choices_by_question.get(question.id, [])
                    ],
                }
                for question in questions
            ],
        },
        "graded_answers": graded_answers,
    }
    if variant_attempt is not None:
        evidence_snapshot['variant_selection'] = {
            'attempt_id': str(variant_attempt.id),
            'sha256': variant_attempt.selection_sha256,
            'question_ids': variant_attempt.selection['question_ids'],
        }
    evidence_sha256 = canonical_json_sha256(evidence_snapshot)

    attempt = QuizAttempt(
        id=attempt_id,
        quiz_id=quiz_id,
        user_id=user_id,
        tenant_id=tenant_id,
        enrollment_id=enrollment.id if enrollment else None,
        content_release_id=content_release_id,
        score_percent=score_percent,
        total_points=total_points,
        earned_points=earned_points,
        passed=passed,
        answers=graded_answers,
        evidence_snapshot=evidence_snapshot,
        evidence_sha256=evidence_sha256,
        started_at=started_at,
        completed_at=completed_at,
        time_spent_seconds=time_spent_seconds,
    )
    db.add(attempt)
    await db.flush()
    await db.refresh(attempt)

    return {
        "attempt": attempt,
        "passed": passed,
        "message": f"{'Поздравляем! Вы прошли тест.' if passed else 'Тест не пройден. Попробуйте ещё раз.'}",
    }


async def get_user_attempts(db: AsyncSession, quiz_id: UUID, user_id: UUID, tenant_id: UUID) -> list[QuizAttempt]:
    """Get attempts for the learner's current course occurrence."""
    from app.modules.enrollments.context import current_enrollment
    from app.modules.lessons.models import Lesson, Module

    course_id = await db.scalar(
        select(Module.course_id)
        .join(Lesson, Lesson.module_id == Module.id)
        .join(Quiz, Quiz.lesson_id == Lesson.id)
        .where(Quiz.id == quiz_id, Quiz.tenant_id == tenant_id)
    )
    enrollment = (
        await current_enrollment(db, tenant_id=tenant_id, user_id=user_id, course_id=course_id)
        if course_id
        else None
    )
    result = await db.execute(
        select(QuizAttempt)
        .where(
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.user_id == user_id,
            QuizAttempt.tenant_id == tenant_id,
            QuizAttempt.enrollment_id == (enrollment.id if enrollment else None),
        )
        .order_by(QuizAttempt.started_at.desc())
    )
    return result.scalars().all()


async def get_quiz_stats(db: AsyncSession, quiz_id: UUID, tenant_id: UUID) -> dict:
    """Get quiz statistics (with tenant isolation)."""
    total_result = await db.execute(
        select(func.count(QuizAttempt.id)).where(
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.tenant_id == tenant_id,
        )
    )
    total_attempts = total_result.scalar() or 0

    passed_result = await db.execute(
        select(func.count(QuizAttempt.id)).where(
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.passed == True,
            QuizAttempt.tenant_id == tenant_id,
        )
    )
    passed_count = passed_result.scalar() or 0

    avg_result = await db.execute(
        select(func.avg(QuizAttempt.score_percent)).where(
            QuizAttempt.quiz_id == quiz_id,
            QuizAttempt.tenant_id == tenant_id,
        )
    )
    avg_score = round(avg_result.scalar() or 0, 1)

    return {
        "total_attempts": total_attempts,
        "passed_count": passed_count,
        "pass_rate": round((passed_count / total_attempts * 100) if total_attempts > 0 else 0, 1),
        "average_score": avg_score,
    }
