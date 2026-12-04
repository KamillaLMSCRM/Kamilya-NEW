from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from fastapi import HTTPException
from sqlalchemy.dialects.postgresql import dialect

from app.modules.ai import job_materials

TENANT = UUID("13fa56d1-d775-4c04-b369-04183b5e9580")
FIRST = UUID("13fa56d1-d775-4c04-b369-04183b5e9581")
MISSING = UUID("13fa56d1-d775-4c04-b369-04183b5e9582")
SECOND = UUID("13fa56d1-d775-4c04-b369-04183b5e9583")


def job(documents, pins=None):
    return (documents, "interrupted", None, ["source_reference_review_required"], "evidence_v3", pins)


@pytest.mark.asyncio
async def test_materials_preserve_order_and_hide_missing_ids(monkeypatch):
    documents = [SimpleNamespace(id=SECOND, title="Second", index_status="ready"),
                 SimpleNamespace(id=FIRST, title="First", index_status="ready")]
    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        SimpleNamespace(first=lambda: job([str(FIRST), str(MISSING), str(SECOND)])), documents,
    ]))
    monkeypatch.setattr(job_materials, "review_enabled", lambda: True)
    review_statuses = AsyncMock(return_value={str(FIRST): "approved", str(SECOND): "in_review"})
    monkeypatch.setattr(job_materials, "statuses", review_statuses)

    result = await job_materials.read_job_materials(db, TENANT, "job")

    assert [item.document_id for item in result.items] == [FIRST, None, SECOND]
    assert [item.title for item in result.items] == ["First", None, "Second"]
    assert [item.review_status for item in result.items] == ["approved", None, "in_review"]
    assert not result.needs_new_approval
    review_statuses.assert_awaited_once_with(db, TENANT, [SECOND, FIRST])
    for query in [call.args[0] for call in db.execute.await_args_list]:
        assert TENANT in query.compile(dialect=dialect()).params.values()


@pytest.mark.asyncio
@pytest.mark.parametrize("approval_changed", [False, True])
async def test_materials_distinguish_same_and_new_approved_edition(monkeypatch, approval_changed):
    previous = [{"document_id": str(FIRST), "approval_id": "prior"}]
    current = [{"document_id": str(FIRST), "approval_id": "new"}] if approval_changed else previous
    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        SimpleNamespace(first=lambda: job([str(FIRST)], previous)),
        [SimpleNamespace(id=FIRST, title="First", index_status="ready")],
    ]))
    monkeypatch.setattr(job_materials, "review_enabled", lambda: True)
    monkeypatch.setattr(job_materials, "statuses", AsyncMock(return_value={str(FIRST): "approved"}))
    monkeypatch.setattr(job_materials, "pin_reviews", AsyncMock(return_value=current))

    result = await job_materials.read_job_materials(db, TENANT, "job")

    assert result.needs_new_approval is (not approval_changed)


@pytest.mark.asyncio
@pytest.mark.parametrize("row", [None, job(None)])
async def test_materials_hide_unknown_or_non_generation_job(row):
    db = SimpleNamespace(execute=AsyncMock(return_value=SimpleNamespace(first=lambda: row)))

    with pytest.raises(HTTPException) as blocked:
        await job_materials.read_job_materials(db, TENANT, "foreign")

    assert blocked.value.status_code == 404
    assert db.execute.await_count == 1
