from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class ChecklistItem(BaseModel):
    key: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    label: str = Field(min_length=1, max_length=500)


class ObservationCreate(BaseModel):
    observer_id: UUID
    title: str = Field(min_length=1, max_length=300)
    checklist: list[ChecklistItem] = Field(min_length=1, max_length=30)

    @field_validator("checklist")
    @classmethod
    def unique_keys(cls, items: list[ChecklistItem]) -> list[ChecklistItem]:
        if len({item.key for item in items}) != len(items):
            raise ValueError("checklist_keys_must_be_unique")
        return items


class ChecklistResult(BaseModel):
    key: str = Field(min_length=1, max_length=80)
    status: Literal["met", "needs_repeat"]


class ObservationSubmit(BaseModel):
    results: list[ChecklistResult] = Field(min_length=1, max_length=30)
    note: str | None = Field(default=None, max_length=2000)


class ObserverOption(BaseModel):
    id: UUID
    full_name: str


class ObservationResponse(BaseModel):
    id: UUID
    enrollment_id: UUID
    learner_id: UUID
    observer_id: UUID
    observer_name: str | None = None
    learner_name: str | None = None
    title: str
    checklist: list[ChecklistItem]
    results: list[ChecklistResult] | None = None
    note: str | None = None
    created_at: datetime
    submitted_at: datetime | None = None


class EnrollmentObservations(BaseModel):
    observers: list[ObserverOption]
    suggestions: list[ChecklistItem]
    items: list[ObservationResponse]
