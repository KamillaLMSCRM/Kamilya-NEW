"""Quiz schemas"""

from datetime import datetime
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class VariantConfig(BaseModel):
    """Optional, author-owned constraints for one server-selected variant."""

    question_count: int = Field(ge=1, le=200)
    topic_quotas: dict[str, int] = Field(default_factory=dict)
    mandatory_question_ids: list[UUID] = Field(default_factory=list)

    @model_validator(mode="after")
    def valid_shape(self) -> Self:
        if any(not key.strip() or count < 1 for key, count in self.topic_quotas.items()):
            raise ValueError("topic quotas require non-empty topics and positive counts")
        if len(set(self.mandatory_question_ids)) != len(self.mandatory_question_ids):
            raise ValueError("mandatory question ids must be unique")
        if len(self.mandatory_question_ids) > self.question_count:
            raise ValueError("mandatory questions exceed variant question count")
        if sum(self.topic_quotas.values()) > self.question_count:
            raise ValueError("topic quotas exceed variant question count")
        return self


class QuizChoiceResponse(BaseModel):
    id: UUID
    text: str
    order_index: int
    is_correct: bool = False
    match_side: Literal["left", "right"] | None = Field(default=None, exclude_if=lambda side: side is None)
    model_config = {"from_attributes": True}


class QuestionResponse(BaseModel):
    id: UUID
    text: str
    type: str
    points: int
    explanation: str | None = None
    source_quote: str | None = None
    order_index: int
    pool_group: str | None = None
    choices: list[QuizChoiceResponse] = []
    model_config = {"from_attributes": True}


class QuizResponse(BaseModel):
    id: UUID
    attempt_enrollment_id: UUID | None = None
    variant_enabled: bool = Field(default=False, exclude_if=lambda value: not value)
    variant_attempt_id: UUID | None = Field(default=None, exclude_if=lambda value: value is None)
    variant_started_at: datetime | None = Field(default=None, exclude_if=lambda value: value is None)
    lesson_id: UUID
    title: str
    pass_score: int
    time_limit: int | None = None
    attempt_limit: int
    deferral_days: int = 7
    review_status: Literal["approved", "needs_review"] = "approved"
    variant_config: VariantConfig | None = None
    questions: list[QuestionResponse] = []
    model_config = {"from_attributes": True}


# --- CRUD schemas ---


class QuizCreate(BaseModel):
    lesson_id: UUID
    title: str
    pass_score: int = 80
    time_limit: int | None = None
    attempt_limit: int = 3
    deferral_days: int = Field(default=7, ge=0, le=3650)
    variant_config: VariantConfig | None = None


class QuizUpdate(BaseModel):
    title: str | None = None
    pass_score: int | None = None
    time_limit: int | None = None
    attempt_limit: int | None = None
    deferral_days: int | None = Field(default=None, ge=0, le=3650)
    variant_config: VariantConfig | None = None


class QuizChoiceCreate(BaseModel):
    text: str
    is_correct: bool = False
    order_index: int = 0


class QuizChoiceUpdate(BaseModel):
    text: str | None = None
    is_correct: bool | None = None
    order_index: int | None = None


class QuestionCreate(BaseModel):
    text: str
    type: str = "MCQ"
    points: int = 1
    explanation: str | None = None
    order_index: int = 0
    pool_group: str | None = None
    choices: list[QuizChoiceCreate] = []


class QuizChoiceUpsert(BaseModel):
    id: UUID | None = None
    text: str
    is_correct: bool = False
    order_index: int


class QuestionUpdate(BaseModel):
    text: str | None = None
    type: str | None = None
    points: int | None = None
    explanation: str | None = None
    order_index: int | None = None
    pool_group: str | None = None
    choices: list[QuizChoiceUpsert] | None = None


# --- Submission schemas ---


class AnswerSubmission(BaseModel):
    question_id: UUID
    selected_choice_ids: list[UUID] = Field(default_factory=list)


class QuizSubmission(BaseModel):
    answers: list[AnswerSubmission]
    time_spent_seconds: int | None = None
    variant_attempt_id: UUID | None = None


class QuizAttemptResponse(BaseModel):
    id: UUID
    quiz_id: UUID
    user_id: UUID
    enrollment_id: UUID | None = None
    content_release_id: UUID | None = None
    score_percent: int
    total_points: int
    earned_points: int
    passed: bool
    # The recording exists and no reviewer has decided yet: the score is real but
    # the learner is not supposed to see it until the decision is recorded.
    review_pending: bool = Field(default=False, exclude_if=lambda value: not value)
    proctoring_status: Literal['pending', 'confirmed', 'rejected', 'technical_failure'] | None = Field(
        default=None, exclude_if=lambda value: value is None,
    )
    started_at: datetime
    completed_at: datetime | None = None
    time_spent_seconds: int | None = None
    model_config = {"from_attributes": True}


class QuizResultResponse(BaseModel):
    attempt: QuizAttemptResponse
    passed: bool
    message: str
    training_evidence_event_id: UUID | None = None
    # True when proctoring recorded this attempt: the score exists but is shown
    # to the learner only after the recording is reviewed.
    review_pending: bool = Field(default=False, exclude_if=lambda value: not value)


class QuizGradedAnswerResponse(BaseModel):
    question_id: UUID
    selected_choice_ids: list[UUID]
    correct_choice_ids: list[UUID]
    is_correct: bool
    points_earned: int
    points_possible: int


class QuizPreviewResultResponse(BaseModel):
    """Non-persistent score returned to a privileged content reviewer."""

    quiz_id: UUID
    score_percent: int
    total_points: int
    earned_points: int
    passed: bool
    graded_answers: list[QuizGradedAnswerResponse]


# --- AI generation schemas (2026-06-26) -------------------------------
# Methodologists used to hand-write 5-15 questions with 4 choices each —
# a 30-60 min task per test. The AI assistant generates a draft from the
# lesson text and the methodologist edits/refines before saving.
#
# Design notes:
# - Sync endpoint (NOT a job+polling pattern). Qwen answers in ~10s,
#   the test payload is small (~2000 tokens). Polling would add
#   client-side complexity for no latency win.
# - We return BOTH the AI draft AND the lesson_id it belongs to so the
#   UI can save it with one POST /v1/quizzes in a single click.
# - The endpoint never writes to the DB. Saving is explicit, so the
#   methodologist always reviews before publishing.


class QuizGenerateRequest(BaseModel):
    """Generate a draft quiz for an existing lesson.

    The lesson is the source of truth — its title and content (truncated
    to 6 KB to fit the Qwen context window with margin) ground the model.
    """

    lesson_id: UUID
    num_questions: int = Field(default=8, ge=3, le=20)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    language: Literal["ru", "kk", "en"] = "ru"
    guidance: str | None = Field(
        default=None,
        max_length=500,
        description="Optional free-form guidance, e.g. 'focus on safety procedures'",
    )


class QuizChoiceDraft(BaseModel):
    """One choice in an AI-generated question. Mirrors QuizChoiceCreate but
    without DB-side fields (no id/order_index — those are assigned on save)."""

    text: str
    is_correct: bool = False


class QuizQuestionDraft(BaseModel):
    """One AI-generated question. Mirrors QuestionCreate but without id/quiz_id."""

    text: str
    type: str = "MCQ"
    points: int = 1
    explanation: str | None = None
    order_index: int = 0
    choices: list[QuizChoiceDraft] = Field(default_factory=list)


class QuizGenerateResponse(BaseModel):
    """The AI draft. Caller reviews then POSTs to /v1/quizzes to persist.

    Includes the resolved title suggestion and the lesson_id so the UI
    can call POST /v1/quizzes with this draft directly."""

    lesson_id: UUID
    suggested_title: str
    suggested_pass_score: int
    questions: list[QuizQuestionDraft]
    model_used: str | None = None  # which tier answered (qwen / deepseek / etc.)
    latency_ms: int | None = None


# --- Grouped listing (for Quiz Constructor UI) ---


class QuizWithLocation(QuizResponse):
    """Quiz with its parent course/module/lesson resolved.

    Returned by GET /v1/quizzes/grouped. The UI uses `location` to render
    the three-column cascade (course → module → lesson) without needing
    a separate preview endpoint, eliminating the previous design where
    quizzes appeared as "orphan" before any preview was loaded.

    `location` is null only for true orphans (quiz whose lesson was
    deleted out from under it). The UI should highlight these so
    methodologists can clean up.
    """

    location: "QuizLocation | None" = None


class QuizLocation(BaseModel):
    """Path from quiz up to its course — used to render cascade UI."""

    course_id: UUID
    course_title: str
    course_status: str  # draft / published / archived
    module_id: UUID
    module_title: str
    module_order_index: int
    lesson_id: UUID
    lesson_title: str
    lesson_order_index: int
    model_config = {"from_attributes": True}


class QuizGroupedResponse(BaseModel):
    """Response for GET /v1/quizzes/grouped.

    Server-side grouped by course → module → lesson → quiz. The UI
    receives a ready-to-render cascade without any client-side
    grouping or extra requests.

    `orphans` lists quizzes whose lesson was deleted out from under them
    or whose lesson_id is null. Surfaced so the methodologist sees real
    orphans (not "everything before preview loaded").
    """

    courses: list["GroupedCourse"]
    orphans: list["OrphanQuiz"] = []


class GroupedCourse(BaseModel):
    id: UUID
    title: str
    status: str
    modules: list["GroupedModule"]


class GroupedModule(BaseModel):
    id: UUID
    title: str
    order_index: int
    lessons: list["GroupedLesson"]


class GroupedLesson(BaseModel):
    id: UUID
    title: str
    order_index: int
    quiz: QuizResponse | None  # None if lesson has no quiz yet


class OrphanQuiz(BaseModel):
    """Quiz whose lesson was deleted or whose lesson_id is null.

    Surfaced separately so UI can warn the methodologist instead of
    silently dropping the quiz.
    """

    quiz: QuizResponse
    lesson_id: UUID | None  # None if FK is null, otherwise points to non-existent lesson


# Rebuild the forward references
QuizWithLocation.model_rebuild()
QuizGroupedResponse.model_rebuild()
