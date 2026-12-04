"""AI Generation — schemas"""
from pydantic import BaseModel, Field, ConfigDict, model_validator
from uuid import UUID
from datetime import datetime
from typing import Any, List, Literal, Optional, Self

# V1 multi-document generation window. A single document keeps the legacy
# path; selecting several documents is capped at five unique sources.
MULTI_DOCUMENT_MAX_SOURCES = 5
CourseFormat = Literal["automatic", "brief", "standard", "detailed"]


class AbandonUnknownGenerationRequest(BaseModel):
    """Explicit acknowledgement; abandoning does not resolve provider outcome or cost."""
    model_config = ConfigDict(extra="forbid")
    acknowledge_outcome_and_cost_unknown: bool = Field(strict=True)


class QuarantineGenerationRequest(BaseModel):
    """Stop an interrupted job without classifying the provider's response or cost."""
    model_config = ConfigDict(extra="forbid")
    acknowledge_retained_stage: bool = Field(strict=True)
    expected_updated_at: datetime


class SourceReferenceDecisionInput(BaseModel):
    """An explicit human interpretation, verified again against the source by the worker."""
    model_config = ConfigDict(extra="forbid")

    document_id: UUID
    source_revision: str = Field(pattern=r"^document:[0-9a-f]{64}$")
    converted_text_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    reference_start: int = Field(ge=0, strict=True)
    reference_end: int = Field(ge=1, strict=True)
    reference_exact: str = Field(min_length=1, max_length=4096)
    target_start: int = Field(ge=0, strict=True)
    target_end: int = Field(ge=1, strict=True)
    target_exact: str = Field(min_length=1, max_length=8192)
    confirmed: Literal[True]

    @model_validator(mode="before")
    @classmethod
    def require_explicit_boolean_confirmation(cls, value: Any) -> Any:
        if not isinstance(value, dict) or value.get("confirmed") is not True:
            raise ValueError("explicit reference decision confirmation is required")
        return value

    @model_validator(mode="after")
    def validate_spans(self) -> Self:
        if (self.reference_end - self.reference_start != len(self.reference_exact)
                or self.target_end - self.target_start != len(self.target_exact)):
            raise ValueError("reference decision span lengths must match exact text")
        return self


class AIGenerateRequest(BaseModel):
    completed_extraction_parent_job_id: UUID | None = None
    course_id: UUID | None = None
    # No upper schema cap: any over-limit document count must reach the
    # endpoint and fail with the stable `too_many_documents` code instead of
    # framework validation leakage. Request-body limits at the ingress bound
    # abuse; the endpoint enforces the 5-source product cap.
    documents: List[UUID] = Field(min_length=1, description="Source document IDs")
    reference_decisions: list[SourceReferenceDecisionInput] = Field(default_factory=list)
    target_audience: str = Field(default="", max_length=2000, description="Target audience description")
    course_intent: str = Field(
        default="",
        max_length=2000,
        description="Optional methodologist guidance; automatic generation remains valid when empty",
    )
    course_format: CourseFormat = "automatic"
    num_modules: int | None = Field(default=None, ge=1, le=10)
    language: Literal["ru", "kk", "en"] = "ru"
    languages: list[Literal["ru", "kk", "en"]] | None = Field(default=None, min_length=1, max_length=3)
    tone: str = Field(default="professional", max_length=100)
    source_strategy: Literal["single_topic", "intentional_combination"] = "single_topic"
    combination_goal: str = Field(default="", max_length=2000)
    reuse_reason: Literal[
        "different_audience",
        "different_language",
        "different_depth",
        "updated_revision",
        "recurring_training",
        "other",
    ] | None = None
    # Set by the UI after the methodologist explicitly confirms the course
    # language for a mixed-language document set. Required before queueing
    # whenever the server reports mixed_language_sources.
    language_confirmed: bool = False

    @model_validator(mode="after")
    def validate_combination_goal(self) -> Self:
        if self.languages is not None and (
            self.language not in self.languages or len(set(self.languages)) != len(self.languages)
        ):
            raise ValueError("course_languages_invalid")
        if any(item.document_id not in self.documents for item in self.reference_decisions):
            raise ValueError("reference decision must belong to a selected document")
        identities = {(item.document_id, item.reference_start, item.reference_end) for item in self.reference_decisions}
        if len(identities) != len(self.reference_decisions):
            raise ValueError("duplicate reference decision")
        # Deduplicate while preserving the user's first-occurrence order so
        # retries stay deterministic and provenance is unambiguous. The
        # per-submission source cap is enforced at the endpoint with a stable
        # machine-readable error code.
        self.documents = list(dict.fromkeys(self.documents))
        if self.source_strategy == "intentional_combination" and len(self.combination_goal.strip()) < 20:
            raise ValueError("combination_goal must explain the shared learning goal (at least 20 characters)")
        if self.course_id is not None and self.reuse_reason is not None:
            raise ValueError(
                "reuse_reason is only valid when creating a new independent course"
            )
        return self


class DocumentCompatibilityRequest(BaseModel):
    documents: List[UUID] = Field(min_length=1)
    course_format: CourseFormat = "automatic"
    num_modules: int | None = Field(default=None, ge=1, le=10)


class DocumentPassportSection(BaseModel):
    document_id: str
    name: str
    role: Literal["primary", "supporting", "unknown"]
    chunk_count: int = Field(ge=1)
    distinct_rows: int = Field(ge=0)


class DocumentPassportResponse(BaseModel):
    confidence: Literal["high", "medium", "low"]
    teachable_units: int = Field(ge=1)
    primary_sections: list[str]
    supporting_sections: list[str]
    unknown_sections: list[str]
    warnings: list[str]
    sections: list[DocumentPassportSection]


class CompatibilityDocument(BaseModel):
    id: UUID
    title: str
    filename: str


class CompatibilityCluster(BaseModel):
    id: str
    label: str
    cohesion: float | None
    documents: list[CompatibilityDocument]


class CourseStructureRecommendation(BaseModel):
    requested_format: CourseFormat
    resolved_format: Literal["brief", "standard", "detailed", "custom"]
    module_count: int = Field(ge=1, le=10)
    lessons_per_module: int = Field(ge=1, le=6)
    recommended_total_lessons: int = Field(ge=1, le=60)
    hard_max_total_lessons: int = Field(ge=1, le=60)
    duration_min_minutes: int = Field(ge=1)
    duration_max_minutes: int = Field(ge=1)
    estimated_duration_minutes: int = Field(ge=5)
    quiz_count: int = Field(ge=1)
    reason_codes: list[str] = Field(default_factory=list)


class DocumentCompatibilityResponse(BaseModel):
    status: Literal["compatible", "mixed", "incompatible", "unverified"]
    score: float | None
    analysis_mode: Literal["semantic", "direct_source"] = "semantic"
    requires_decision: bool
    clusters: list[CompatibilityCluster]
    recommended_structure: CourseStructureRecommendation | None = None
    source_passport: DocumentPassportResponse | None = None


SavedGenerationStage = Literal["plan", "lesson", "review", "repair"]


class AIJobResponse(BaseModel):
    id: str
    status: str
    status_stream_available: bool = False
    retained_response_replay_available: bool = False
    resume_available: bool | None = None
    assessment_draft_unavailable: bool = False
    saved_generation_stage: SavedGenerationStage | None = None
    abandon_available: bool = False
    job_type: str = "other"
    course_id: UUID | None
    created_at: datetime
    updated_at: datetime
    started_at: datetime | None = None
    progress: int = 0
    stage: str = ""
    message: str = ""
    errors: list[dict[str, str] | str] | None = None
    queue_position: int | None = Field(default=None, ge=1)
    estimated_wait_seconds: int | None = Field(default=None, ge=0)
    progress_current: int | None = Field(default=None, ge=0)
    progress_total: int | None = Field(default=None, ge=1)
    estimated_remaining_seconds: int | None = Field(default=None, ge=0)
    progress_attempt: int | None = Field(default=None, ge=1)
    progress_provider: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        pattern=r"^[A-Za-z0-9._:-]+$",
    )
    tenant_active_jobs: int | None = Field(default=None, ge=0)
    tenant_active_limit: int | None = Field(default=None, ge=1)
    # Present only when the selected multi-document set spans several scripts;
    # the UI must ask the methodologist which course language to use.
    mixed_language_warning: dict[str, Any] | None = None


class AIJobProgress(BaseModel):
    job_id: str
    status: str
    stage: str
    progress: int
    message: str
    course_id: UUID | None = None


# ── Chat with AI assistant (methodologist review) ─────────────────────

class AIChatHistoryTurn(BaseModel):
    """Untrusted text only; never a tool receipt or execution authority."""
    model_config = ConfigDict(extra="forbid", frozen=True)
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=24500)


class AIChatHistory(BaseModel):
    """Ephemeral, whole exchanges bound to the current editor focus."""
    model_config = ConfigDict(extra="forbid", frozen=True)
    version: Literal[1] = 1
    course_id: UUID
    context: Literal["course", "module", "lesson"]
    target_id: UUID | None = None
    language: Literal["ru", "kk", "en"]
    turns: list[AIChatHistoryTurn] = Field(min_length=2, max_length=8)

    @model_validator(mode="after")
    def validate_exchanges(self) -> Self:
        if len(self.turns) % 2:
            raise ValueError("History must contain completed exchanges")
        for index, turn in enumerate(self.turns):
            expected = "user" if index % 2 == 0 else "assistant"
            if turn.role != expected or not turn.content.strip() or turn.role == "user" and len(turn.content) > 2000:
                raise ValueError("Invalid history exchange")
        if sum(len(turn.content) for turn in self.turns) > 32000 or sum(len(turn.content.encode("utf-8")) for turn in self.turns) > 128000:
            raise ValueError("History context budget exceeded")
        return self


class AIChatRequest(BaseModel):
    """Body for POST /ai/chat — assistant that helps review and refine
    AI-generated course content. Scoped to a course (and optionally a
    specific lesson or module) so the LLM has relevant context."""
    course_id: UUID
    context: Literal["course", "module", "lesson"] = "course"
    target_id: Optional[UUID] = None  # required when context=module|lesson
    message: str = Field(..., min_length=1, max_length=2000)
    language: Literal["ru", "kk", "en"] = "ru"
    intent: Literal["course_review", "content_revision", "audience_recommendation"] | None = None
    review_provider: Literal["chatgpt_reserve"] | None = None
    history: AIChatHistory | None = None
    durable_request_id: UUID | None = None

    @model_validator(mode="after")
    def validate_history_scope(self) -> Self:
        if self.review_provider is not None and (
            self.intent != "course_review" or self.context != "course" or self.target_id is not None
        ):
            raise ValueError("Provider selection requires whole-course review")
        if self.durable_request_id is not None and (
            self.context != "lesson" or self.target_id is None or self.history is not None
            or self.intent == "audience_recommendation"
        ):
            raise ValueError("Durable dialogue requires a lesson and server-owned history")
        if self.history and (self.history.course_id, self.history.context, self.history.target_id, self.history.language) != (self.course_id, self.context, self.target_id, self.language):
            raise ValueError("History belongs to a different chat context")
        return self


class AudienceRecommendationScope(BaseModel):
    """Aggregate audience scope; ``reasons`` contains stable i18n codes."""
    type: Literal["organization", "department", "position", "cohort"]
    id: UUID | None = None
    name: str
    employee_count: int = Field(ge=0)
    priority: Literal["primary", "secondary"]
    confidence: Literal["high", "medium", "low"]
    reasons: list[str] = Field(default_factory=list)


class AudienceRecommendation(BaseModel):
    """Validated, aggregate-only audience advice.

    This is deliberately a recommendation contract, not an assignment
    command. ``assignment_url`` is a navigation hint for published courses;
    it never carries a write action or a preselected mutation payload.
    """

    course_status: Literal["draft", "review", "published", "archived"]
    recommended_scopes: list[AudienceRecommendationScope] = Field(default_factory=list)
    matched_employee_count: int = Field(ge=0)
    already_enrolled_count: int = Field(ge=0)
    # Stable warning codes; clients localize them instead of receiving prose.
    data_warnings: list[str] = Field(default_factory=list)
    assignment_url: str | None = None


class AIChatResponse(BaseModel):
    """LLM reply, optionally with an inline suggestion the methodologist
    can apply directly to a lesson. If the assistant wraps a rewrite in
    [APPLY_LESSON:uuid]…[/APPLY_LESSON] tags, backend extracts the body,
    strips the tags from `reply`, and exposes the parsed suggestion
    here for the UI's one-click apply button.
    """
    reply: str = Field(min_length=1, max_length=12_000)
    # Admission to ephemeral dialogue context, not a grounding or execution certificate.
    history_eligible: bool = True
    apply_lesson_id: Optional[UUID] = None
    apply_lesson_content: Optional[str] = Field(default=None, max_length=12_000)
    apply_lesson_title_hint: Optional[str] = Field(default=None, max_length=240)
    audience_recommendation: AudienceRecommendation | None = None
    model_config = ConfigDict(protected_namespaces=())


class AILessonDialogueExchangeResponse(BaseModel):
    id: UUID
    message: str = Field(min_length=1, max_length=2000)
    response: AIChatResponse
    created_at: datetime


class AILessonDialogueHistoryResponse(BaseModel):
    exchanges: list[AILessonDialogueExchangeResponse] = Field(max_length=20)
    has_more: bool
    next_before: UUID | None = None
    pending_request_id: UUID | None = None
    interrupted_request_id: UUID | None = None


# ── Regenerate module / lesson ────────────────────────────────────────

class AIRegenerateModuleRequest(BaseModel):
    guidance: str = Field(default="", max_length=1000,
                          description="Optional guidance to nudge the rewrite")
    language: str = "ru"


class AIRegenerateLessonRequest(BaseModel):
    guidance: str = Field(default="", max_length=1000)
    regenerate_quiz: bool = Field(default=True,
                                  description="Also regenerate the quiz for this lesson")
