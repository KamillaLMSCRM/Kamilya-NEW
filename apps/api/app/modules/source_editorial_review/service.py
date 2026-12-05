"""Own the source-review lifecycle, admission, and historical snapshot readback."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

from fastapi import HTTPException
from sqlalchemy import case, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.document import Document
from app.modules.ai.v3.source_units import plan_source_units
from app.modules.source_editorial_review.domain import (
    POLICY,
    ApprovedEditorialDocument,
    ReviewCommand,
    ReviewConflictError,
    ReviewState,
    text_hash,
    validated_preparation,
)
from app.modules.source_editorial_review.domain import SOURCE_PINS as SOURCE_PINS
from app.modules.source_editorial_review.models import DocumentEditorialEvent as Event
from app.modules.source_editorial_review.question_context import POLICY as QUESTION_CONTEXT_POLICY
from app.modules.source_editorial_review.question_evidence import verified_edit_scopes
from app.modules.source_editorial_review.recovery import interrupted_text_request, recoverable_turn
from app.modules.source_preparation.domain import POLICY as PREPARATION_POLICY
from app.modules.source_preparation.preparation import _VISUAL_REVIEW_POLICY

_SHA = re.compile(r"[0-9a-f]{64}")
_ANALYSIS_STALE_AFTER = timedelta(minutes=20)
# Cursor transport quantum only: every row/payload is still returned.
_HISTORY_FETCH_ROWS = 8


def review_enabled() -> bool:
    settings = get_settings()
    configured = settings.SOURCE_EDITORIAL_REVIEW_ENABLED
    return configured if configured is not None else settings.APP_ENV != "test"


async def guard_source_transaction(db: AsyncSession) -> None:
    """A lost pre-claim client must not leave a document locked indefinitely.

    This bounds only idle row-lock transactions. Model work runs outside them;
    active SQL/cursor fetches are unaffected. LOCAL resets on commit/rollback.
    """
    await db.execute(text("SET LOCAL idle_in_transaction_session_timeout = '60s'"))


async def owned_document(db: AsyncSession, tenant_id: UUID, document_id: UUID, *, lock: bool = False) -> Document:
    query = select(Document).where(Document.id == document_id, Document.tenant_id == tenant_id,
                                   Document.lifecycle_status == "active")
    if lock:
        await guard_source_transaction(db)
        query = query.with_for_update().execution_options(populate_existing=True)
    row = await db.scalar(query)
    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return row


async def history(db: AsyncSession, tenant_id: UUID, document_id: UUID, until: int | None = None) -> list[Event]:
    query = select(Event).where(Event.tenant_id == tenant_id, Event.document_id == document_id)
    if until is not None:
        query = query.where(Event.sequence <= until)
    cursor = await db.stream_scalars(query.order_by(Event.sequence).execution_options(
        yield_per=_HISTORY_FETCH_ROWS))
    try:
        return [row async for row in cursor]
    finally:
        await cursor.close()


@dataclass(frozen=True)
class EventHead:
    id: UUID
    sequence: int
    kind: str
    payload: Mapping[str, Any]


async def latest_event(db: AsyncSession, tenant_id: UUID, document_id: UUID) -> EventHead | None:
    """Ownership needs a claim identifier, never the source/custody archive."""
    row = (await db.execute(select(Event.id, Event.sequence, Event.kind, Event.payload["claim_id"].astext)
        .where(Event.tenant_id == tenant_id, Event.document_id == document_id)
        .order_by(Event.sequence.desc()).limit(1))).one_or_none()
    return EventHead(row[0], row[1], row[2], {"claim_id": row[3]}) if row is not None else None


def read_state(rows: Sequence[Event], blob_sha: object) -> ReviewState:
    state = ReviewState()
    for row in rows:
        if row.original_blob_sha256 != blob_sha:
            raise ReviewConflictError("source_review_original_changed")
        if row.payload.get("preparation") is not None:
            try:
                validated_preparation(row.payload["preparation"], str(blob_sha))
            except (TypeError, ValueError, KeyError) as exc:
                raise ReviewConflictError("source_review_preparation_invalid") from exc
        state.apply(row.sequence, row.kind, row.payload)
        if (row.kind == "analysis_block"
                and row.payload.get("key") == f"{PREPARATION_POLICY}:manifest:{blob_sha}"):
            result = row.payload.get("result")
            if not isinstance(result, dict) or "manifest" not in result:
                raise ReviewConflictError("source_review_preparation_invalid")
            if result.get("visual_review_policy") == _VISUAL_REVIEW_POLICY:
                state.hydrate_manifest(result["manifest"], str(blob_sha))
    if state.status == 'in_review':
        state.issues = verified_edit_scopes(state.original, state.issues)
    return state


def verified_preparation_binding(rows: Sequence[Event], blob_sha: str, binding: object) -> bool:
    """Trust only an exact manifest checkpoint that completed visual review."""
    try:
        package, _ = validated_preparation(binding, blob_sha)
    except (TypeError, ValueError, KeyError):
        return False
    key = f"{PREPARATION_POLICY}:manifest:{blob_sha}"
    for row in rows:
        if row.kind != "analysis_block" or row.original_blob_sha256 != blob_sha or row.payload.get("key") != key:
            continue
        result = row.payload.get("result")
        if (isinstance(result, dict) and result.get("visual_review_policy") == _VISUAL_REVIEW_POLICY
                and result.get("manifest") == package.model_dump()):
            return True
    return False


def requires_retry_acknowledgement(rows: Sequence[Event]) -> bool:
    if not rows or rows[-1].kind != "failed":
        return False
    payload = rows[-1].payload
    phase = payload.get("phase")
    return payload.get("unknown_visual_outcome") is True or payload.get("code") == "source_review_provider_outcome_unknown" or (
        payload.get("code") == "source_review_timeout" and isinstance(phase, str) and phase.endswith("_request"))


def retry_blocked_unknown_visual(rows: Sequence[Event]) -> bool:
    if not rows or rows[-1].kind != "failed":
        return False
    payload = rows[-1].payload
    return payload.get("unknown_visual_outcome") is True or (
        payload.get("code") == "source_review_provider_outcome_unknown" and payload.get("phase") == "source_extraction")


def continuation_pending(rows: Sequence[Event], blob_sha: str) -> bool:
    if not rows or rows[-1].kind != "queued":
        return False
    current = rows[-1]
    payload = current.payload
    try:
        claim_id = UUID(str(payload.get("continuation_from")))
    except (ValueError, TypeError, AttributeError):
        return False
    if "preparation" in payload and not verified_preparation_binding(rows, blob_sha, payload["preparation"]):
        return False
    claim = next((row for row in rows if row.id == claim_id and row.kind == "running"
                  and row.sequence < current.sequence and row.actor_id == current.actor_id
                  and row.original_blob_sha256 == blob_sha), None)
    if claim is None or current.original_blob_sha256 != blob_sha:
        return False
    try:
        parent_id = UUID(str(claim.payload.get("queued_event_id")))
    except (TypeError, ValueError, AttributeError):
        return False
    parent = next((row for row in rows if row.id == parent_id and row.kind == "queued"
                   and row.sequence == claim.sequence - 1 and row.actor_id == claim.actor_id
                   and row.original_blob_sha256 == blob_sha), None)
    if parent is None or parent.payload.get("pages") != payload.get("pages"):
        return False
    if parent.payload.get("preparation") is not None and parent.payload["preparation"] != payload.get("preparation"):
        return False
    return all(row.kind == "analysis_block" and row.payload.get("claim_id") == str(claim_id)
               and row.actor_id == claim.actor_id and row.original_blob_sha256 == blob_sha for row in rows
               if claim.sequence < row.sequence < current.sequence)


def latest_status(rows: Sequence[Event]) -> str:
    if not rows:
        return "not_started"
    row = rows[-1]
    if row.kind in {"queued", "running", "analysis_block"} and row.created_at < datetime.now(UTC) - _ANALYSIS_STALE_AFTER:
        return "interrupted"
    return {"approved": "approved", "queued": "queued", "running": "running", "analysis_block": "running", "failed": "failed"}.get(
        row.kind, "in_review"
    )


def public_event(row: Event) -> dict[str, Any]:
    return {"id": row.id, "revision": row.sequence, "kind": row.kind,
            "actor_id": row.actor_id, "created_at": row.created_at}


def snapshot_identity(row: Event) -> dict[str, Any]:
    return {"document_id": str(row.document_id), "approval_id": str(row.id), "revision": row.sequence,
            "original_blob_sha256": row.original_blob_sha256, "working_sha256": row.payload["working_sha256"]}


def public_preparation(doc: Document, state: ReviewState) -> dict[str, Any] | None:
    if state.preparation is None:
        return None
    try:
        manifest, selected = validated_preparation(state.preparation, str(doc.content_sha256), state.original)
    except (TypeError, ValueError, KeyError) as exc:
        raise ReviewConflictError("source_review_preparation_invalid") from exc
    indices = {block.id: index for index, block in enumerate(manifest.blocks)}
    parts = []
    asset_parts: dict[str, str] = {}
    for part in manifest.parts:
        blocks = manifest.blocks[indices[part.first_block]:indices[part.last_block] + 1]
        pages = [block.page for block in blocks if block.page is not None]
        parts.append({"id": part.id, "title": part.title, "role": part.role, "reason": part.reason,
                      "page_first": min(pages) if pages else None, "page_last": max(pages) if pages else None,
                      "block_count": len(blocks)})
        for block in blocks:
            for asset_id in block.asset_ids:
                asset_parts.setdefault(asset_id, part.id)
    base = f"/v1/documents/{doc.id}/editorial-review/assets"
    return {"policy": manifest.policy, "sha256": manifest.sha256, "selected_part_ids": selected, "parts": parts,
            "assets": [{"id": asset.id, "caption": asset.caption, "kind": asset.kind,
                        "status": "needs_review" if asset.uncertainties else "ready",
                        "width": asset.width, "height": asset.height, "part_id": asset_parts.get(asset.id),
                        "preview_url": f"{base}/{asset.id}?preparation_sha256={manifest.sha256}"}
                       for asset in manifest.assets]}


def can_recheck_questions(rows: Sequence[Event], state: ReviewState) -> bool:
    """An explicit, revision-guarded refresh of an unapproved legacy table review."""
    if (state.status != "in_review" or state.disabled_auto
            or any(row.get("decision") == "replace" for row in state.decisions.values())):
        return False
    analyzed = next((row for row in reversed(rows) if row.kind == "analyzed"), None)
    return bool(analyzed is not None and analyzed.payload.get("question_context_policy") != QUESTION_CONTEXT_POLICY
                and any(unit.kind == "table_row" for unit in plan_source_units(state.original, allow_spaced_tables=True)))


def review_view(doc: Document, rows: Sequence[Event], state: ReviewState, receipt: Event | None = None,
                *, actor_id: UUID | None = None) -> dict[str, Any]:
    journal: list[dict[str, Any]] = []
    analysis = None
    for row in rows:
        if row.kind == "analyzed":
            analysis = {key: row.payload.get(key) for key in ("model_calls", "usage", "policy", "analysis_policy",
                                                               "usage_complete", "previous_failed_usage", "question_context_policy")}
            journal.extend({**public_event(row), **change, "kind": "automatic", "item_id": change["id"],
                            "actor_id": None, "policy": row.payload["policy"]}
                           for change in row.payload["automatic"])
        elif row.kind in {"resolved", "issue_reopened", "auto_undone", "approved", "reopened"}:
            event_kind = "manual_edit" if row.kind == "resolved" and "manual_issue" in row.payload else row.kind
            for edit in row.payload.get('source_changes', [row.payload]):
                journal.append({**public_event(row), "kind": event_kind, **{key: edit[key] for key in
                    ("item_id", "start", "end", "before", "after", "reason", "decision", "working_sha256")
                    if key in edit}, **({'item_id': edit['id'], 'parent_item_id': row.payload['item_id']}
                                       if row.payload.get('source_changes') else {})})
        elif row.kind == "queued" and row.request_id and row.payload.get("preparation"):
            journal.append({**public_event(row), "kind": "selection", "selected_part_ids": row.payload["preparation"]["selected_part_ids"]})
    working = state.working()[0] if state.original else None
    failure_phase = rows[-1].payload.get("phase") if rows and rows[-1].kind == "failed" else None
    stale_preparation = (state.status == "in_review" and state.preparation is not None
                         and not verified_preparation_binding(rows, str(doc.content_sha256), state.preparation))
    recovery = recoverable_turn(rows, str(doc.content_sha256), actor_id,
                               interrupted=latest_status(rows) == "interrupted")
    if recovery is not None and not verified_preparation_binding(rows, str(doc.content_sha256), recovery[1].payload["preparation"]):
        recovery = None
    interrupted_unknown = bool(recovery is None and rows and rows[-1].kind in {"running", "analysis_block"}
                               and latest_status(rows) == "interrupted")
    retryable_text = interrupted_text_request(rows, str(doc.content_sha256), actor_id, interrupted=interrupted_unknown)
    can_acknowledge_text = retryable_text is not None and verified_preparation_binding(
        rows, str(doc.content_sha256), retryable_text[2].payload["preparation"])
    return {"document_id": doc.id, "title": doc.title, "document_version": doc.version,
            "revision": state.revision, "status": latest_status(rows),
            "status_stream_available": get_settings().SOURCE_REVIEW_STATUS_SSE_ENABLED,
            "requires_retry_acknowledgement": requires_retry_acknowledgement(rows) or can_acknowledge_text,
            "retry_blocked_unknown_visual": retry_blocked_unknown_visual(rows),
            "continuation_pending": recovery is not None or continuation_pending(rows, str(doc.content_sha256)),
            "can_recheck": can_recheck_questions(rows, state),
            "error": ("source_review_provider_outcome_unknown" if can_acknowledge_text else
                      "source_review_interrupted_outcome_unknown" if interrupted_unknown else
                      "source_review_preparation_stale" if stale_preparation else state.error),
            "failure_phase": failure_phase if failure_phase in (
                "source_extraction", "source_contract", "provider_readiness", "editor_request", "editor_response",
                "independent_review_request", "independent_review_response", "continuation_handoff",
            ) else None,
            "pdf": str(doc.filename or "").lower().endswith(".pdf"),
            "pages": state.pages,
            "preparation": public_preparation(doc, state),
            "questions": [{**issue, "resolution": state.decisions.get(key)} for key, issue in state.issues.items()],
            "automatic": [{**change, "undone": key in state.disabled_auto}
                          for key, change in state.automatic.items()],
            "original_text": state.original or None, "working_text": working,
            "approval": ({**snapshot_identity(rows[-1]), "actor_id": rows[-1].actor_id,
                          "created_at": rows[-1].created_at} if state.approval else None),
            "journal": journal, "analysis": analysis, "receipt": public_event(receipt) if receipt else None}


def _command_digest(command: ReviewCommand) -> str:
    # Preserve the identity of requests recorded before page selection existed.
    exclude = {name for name in ("pages", "selected_part_ids", "preparation_sha256", "acknowledge_outcome_and_cost_unknown", "source_changes")
               if getattr(command, name) is None}
    return text_hash(command.model_dump_json(exclude=exclude))


def add_event(
    db: AsyncSession, doc: Document, *, actor_id: UUID, sequence: int, kind: str, payload: dict[str, Any],
    command: ReviewCommand | None = None,
) -> Event:
    blob = str(doc.content_sha256 or "")
    if not _SHA.fullmatch(blob):
        raise ReviewConflictError("source_review_original_unavailable")
    row = Event(id=uuid4(), document_id=UUID(str(doc.id)), tenant_id=UUID(str(doc.tenant_id)),
                actor_id=actor_id, sequence=sequence, kind=kind, original_blob_sha256=blob, payload=payload,
                request_id=command.request_id if command else None,
                command_sha256=_command_digest(command) if command else None)
    db.add(row)
    return row


async def apply_command(
    db: AsyncSession, doc: Document, actor_id: UUID, command: ReviewCommand,
) -> tuple[list[Event], ReviewState, Event, bool]:
    rows = await history(db, UUID(str(doc.tenant_id)), UUID(str(doc.id)))
    state = read_state(rows, doc.content_sha256)
    duplicate = next((row for row in rows if row.request_id == command.request_id), None)
    if duplicate:
        if duplicate.actor_id != actor_id or duplicate.command_sha256 != _command_digest(command):
            raise ReviewConflictError("source_review_request_id_conflict")
        return rows, state, duplicate, duplicate.kind == "queued" and state.status == "queued" and rows[-1] is duplicate
    if command.expected_revision != state.revision:
        raise ReviewConflictError("source_review_revision_conflict")
    if command.action == "start" and continuation_pending(rows, str(doc.content_sha256)):
        if command.acknowledge_outcome_and_cost_unknown is not None or command.pages is not None:
            raise ReviewConflictError("source_review_action_not_available")
        return rows, state, rows[-1], True
    if command.action == "start" and command.acknowledge_outcome_and_cost_unknown is True:
        stale = interrupted_text_request(rows, str(doc.content_sha256), actor_id,
                                         interrupted=latest_status(rows) == "interrupted")
        if stale is not None:
            key, claim, parent = stale
            binding = parent.payload["preparation"]
            if command.pages is not None or not verified_preparation_binding(rows, str(doc.content_sha256), binding):
                raise ReviewConflictError("source_review_action_not_available")
            failed = add_event(db, doc, actor_id=actor_id, sequence=state.revision + 1, kind="failed",
                payload={"code": "source_review_provider_outcome_unknown", "cause_class": "StaleOwnedTextRequest",
                         "claim_id": str(claim.id), "unknown_request_key": key, "usage_complete": False})
            resume_payload = {"preparation": binding,
                              "acknowledged_unknown": {"failure_event_id": str(failed.id),
                                                       "request_id": str(command.request_id), "actor_id": str(actor_id)}}
            if "pages" in parent.payload:
                resume_payload["pages"] = parent.payload["pages"]
            event = add_event(db, doc, actor_id=actor_id, sequence=state.revision + 2, kind="queued",
                              payload=resume_payload, command=command)
            await db.flush()
            state.apply(failed.sequence, failed.kind, failed.payload)
            state.apply(event.sequence, event.kind, event.payload)
            return [*rows, failed, event], state, event, True
    requires_ack = requires_retry_acknowledgement(rows)
    if requires_ack and command.action in {"start", "select_parts"}:
        if retry_blocked_unknown_visual(rows):
            raise ReviewConflictError("source_review_visual_outcome_unknown")
        if command.action != "start" or command.acknowledge_outcome_and_cost_unknown is not True:
            raise ReviewConflictError("source_review_retry_ack_required")
    elif command.acknowledge_outcome_and_cost_unknown is True:
        raise ReviewConflictError("source_review_action_not_available")
    recovery = recoverable_turn(rows, str(doc.content_sha256), actor_id,
                               interrupted=latest_status(rows) == "interrupted")
    if command.action == "start" and recovery is not None:
        claim, parent = recovery
        binding = parent.payload["preparation"]
        if (command.pages is not None or command.acknowledge_outcome_and_cost_unknown is not None
                or not verified_preparation_binding(rows, str(doc.content_sha256), binding)):
            raise ReviewConflictError("source_review_action_not_available")
        recovery_payload = {"continuation_from": str(claim.id), "preparation": binding,
                            "recovered_terminal_checkpoint": str(rows[-1].id)}
        if "pages" in parent.payload:
            recovery_payload["pages"] = parent.payload["pages"]
        event = add_event(db, doc, actor_id=actor_id, sequence=state.revision + 1,
                          kind="queued", payload=recovery_payload, command=command)
        await db.flush()
        state.apply(event.sequence, "queued", recovery_payload)
        return [*rows, event], state, event, True
    if (latest_status(rows) == "interrupted" and rows[-1].kind in {"running", "analysis_block"}
            and command.action in {"start", "select_parts"}):
        raise ReviewConflictError("source_review_interrupted_outcome_unknown")
    if latest_status(rows) == "interrupted":
        state.status = "failed"
    stale_in_review = (state.status == "in_review" and state.preparation is not None
                       and not verified_preparation_binding(rows, str(doc.content_sha256), state.preparation))
    payload: dict[str, Any]
    if command.action == "start" and not stale_in_review and can_recheck_questions(rows, state):
        if command.pages is not None and command.pages.model_dump() != state.pages:
            raise ReviewConflictError("source_review_preparation_changed")
        kind, payload = "queued", {**({"preparation": state.preparation} if state.preparation is not None else {}),
                                   **({"pages": state.pages} if state.pages else {})}
    elif stale_in_review and command.action in {"start", "approve"}:
        if command.action == "approve":
            raise ReviewConflictError("source_review_preparation_stale")
        if command.pages is not None and command.pages.model_dump() != state.pages:
            raise ReviewConflictError("source_review_preparation_changed")
        kind, payload = "queued", ({"pages": state.pages} if state.pages else {})
    else:
        kind, payload = state.plan(command)
    if kind == "queued" and payload.get("preparation") is not None and not verified_preparation_binding(
            rows, str(doc.content_sha256), payload["preparation"]):
        if command.action != "start":
            raise ReviewConflictError("source_review_preparation_stale")
        payload = {"pages": state.pages} if state.pages else {}
    if kind == "queued" and requires_ack:
        payload = {**payload, "acknowledged_unknown": {"failure_event_id": str(rows[-1].id),
                    "request_id": str(command.request_id), "actor_id": str(actor_id)}}
    event = add_event(db, doc, actor_id=actor_id, sequence=state.revision + 1, kind=kind,
                      payload=payload, command=command)
    await db.flush()
    state.apply(event.sequence, kind, payload)
    return [*rows, event], state, event, kind == "queued"


async def statuses(db: AsyncSession, tenant_id: UUID, ids: Sequence[UUID]) -> dict[str, str]:
    values, _ = await statuses_with_revisions(db, tenant_id, ids)
    return values


async def statuses_with_revisions(
    db: AsyncSession, tenant_id: UUID, ids: Sequence[UUID]
) -> tuple[dict[str, str], dict[str, int]]:
    if not ids:
        return {}, {}
    stmt = (select(Event.document_id, Event.kind, Event.created_at, Event.original_blob_sha256,
                   Document.content_sha256, Event.sequence)
            .join(Document, (Document.id == Event.document_id) & (Document.tenant_id == tenant_id))
            .where(Event.tenant_id == tenant_id, Event.document_id.in_(ids), Document.lifecycle_status == "active")
            .distinct(Event.document_id).order_by(Event.document_id, Event.sequence.desc()))
    values = {str(doc_id): "not_started" for doc_id in ids}
    revisions: dict[str, int] = {}
    for doc_id, kind, created, frozen_sha, blob_sha, sequence in (await db.execute(stmt)).all():
        values[str(doc_id)] = _review_status(kind, created, frozen_sha, blob_sha)
        revisions[str(doc_id)] = sequence
    return values, revisions


def _review_status(kind: str, created: datetime, frozen_sha: str, blob_sha: str | None) -> str:
    if frozen_sha != blob_sha:
        return "source_changed"
    if kind in {"queued", "running", "analysis_block"} and created < datetime.now(UTC) - _ANALYSIS_STALE_AFTER:
        return "interrupted"
    if kind == "analysis_block":
        return "running"
    return kind if kind in {"queued", "running", "failed", "approved"} else "in_review"


async def review_queue(db: AsyncSession, tenant_id: UUID, offset: int, limit: int) -> dict[str, Any]:
    latest = (
        select(Event.document_id, Event.kind, Event.created_at, Event.original_blob_sha256, Event.sequence)
        .where(Event.tenant_id == tenant_id)
        .distinct(Event.document_id)
        .order_by(Event.document_id, Event.sequence.desc())
        .subquery()
    )
    rows = (await db.execute(
        select(latest.c.document_id, Document.title, latest.c.kind, latest.c.created_at,
               latest.c.original_blob_sha256, Document.content_sha256, latest.c.sequence)
        .join(Document, Document.id == latest.c.document_id)
        .where(Document.tenant_id == tenant_id, Document.lifecycle_status == "active")
        .order_by(case((latest.c.kind == "approved", 1), else_=0),
                  latest.c.created_at.desc(), latest.c.document_id)
        .offset(offset).limit(limit + 1)
    )).all()
    items: list[dict[str, Any]] = []
    active_revisions: dict[UUID, tuple[str, int]] = {}
    for doc_id, title, kind, created, frozen_sha, blob_sha, sequence in rows[:limit]:
        status = _review_status(kind, created, frozen_sha, blob_sha)
        items.append({"document_id": str(doc_id), "title": title, "status": status, "open_questions": None})
        if status == "in_review":
            active_revisions[doc_id] = (frozen_sha, sequence)

    if active_revisions:
        # Read only question/decision fields from the accepted review revision.
        # Full original text and model receipts are not part of this queue.
        events = (await db.execute(
            select(Event.document_id, Event.kind, Event.original_blob_sha256, Event.sequence,
                   case((Event.kind == "analyzed", Event.payload["issues"])),
                   Event.payload["item_id"].astext)
            .where(Event.tenant_id == tenant_id, Event.document_id.in_(active_revisions),
                   Event.kind.in_(("analyzed", "resolved", "issue_reopened")))
            .order_by(Event.document_id, Event.sequence)
        )).all()
        open_ids: dict[str, set[str]] = {}
        for doc_id, kind, frozen_sha, sequence, issues, item_id in events:
            active_sha, active_sequence = active_revisions[doc_id]
            if frozen_sha != active_sha or sequence > active_sequence:
                continue
            key = str(doc_id)
            if kind == "analyzed" and isinstance(issues, list):
                open_ids[key] = {str(issue["id"]) for issue in issues}
            elif key in open_ids and item_id:
                if kind == "issue_reopened":
                    open_ids[key].add(item_id)
                else:
                    open_ids[key].discard(item_id)
        for item in items:
            if item["document_id"] in open_ids:
                item["open_questions"] = len(open_ids[item["document_id"]])

    return {"items": items, "next_offset": offset + limit if len(rows) > limit else None}


async def pin_reviews(db: AsyncSession, tenant_id: UUID, ids: Sequence[UUID]) -> list[dict[str, Any]]:
    """Called after document locks, before quota reservation or queue creation."""
    pins = []
    missing = []
    for doc_id in ids:
        row = await db.scalar(select(Event).where(Event.tenant_id == tenant_id, Event.document_id == doc_id)
                              .order_by(Event.sequence.desc()).limit(1))
        doc = await owned_document(db, tenant_id, doc_id)
        if row is None or row.kind != "approved" or row.original_blob_sha256 != doc.content_sha256:
            missing.append(str(doc_id))
        else:
            pins.append(snapshot_identity(row))
    if missing:
        raise HTTPException(status_code=409, detail={"code": "source_editorial_review_required",
                                                     "document_ids": missing})
    return pins


async def read_approval(db: AsyncSession, tenant_id: UUID, doc: Document, approval_id: UUID) -> tuple[Event, ReviewState]:
    event = await db.scalar(select(Event).where(Event.tenant_id == tenant_id, Event.document_id == doc.id,
                                                Event.id == approval_id, Event.kind == "approved"))
    if event is None:
        raise HTTPException(status_code=404, detail="Source edition not found")
    state = read_state(await history(db, tenant_id, UUID(str(doc.id)), event.sequence), doc.content_sha256)
    expected = {**event.payload}
    working, spans = state.working()
    rebuilt: dict[str, Any] = {"working": working, "working_sha256": text_hash(working),
               "original_sha256": text_hash(state.original), "spans": spans, "policy": POLICY}
    if state.pages:
        rebuilt["pages"] = state.pages
    if state.preparation:
        rebuilt["preparation"] = state.preparation
    if (state.status != "approved" or state.issues.keys() - state.decisions.keys() or expected != rebuilt):
        raise ReviewConflictError("source_review_snapshot_invalid")
    return event, state


async def resolve_pins(
    db: AsyncSession, tenant_id: UUID, selected: Sequence[str], raw_pins: object,
) -> dict[str, ApprovedEditorialDocument]:
    """Resolve only the immutable approved rows named by the owned job."""
    if (not isinstance(raw_pins, list) or len(raw_pins) != len(selected) or not selected
            or len(set(selected)) != len(selected)):
        raise ReviewConflictError("source_review_pins_invalid")
    result: dict[str, ApprovedEditorialDocument] = {}
    for doc_id, pin in zip(selected, raw_pins, strict=True):
        if not isinstance(pin, dict) or pin.get("document_id") != doc_id:
            raise ReviewConflictError("source_review_pins_invalid")
        try:
            approval_id = UUID(str(pin.get("approval_id")))
            doc = await owned_document(db, tenant_id, UUID(doc_id))
            event, state = await read_approval(db, tenant_id, doc, approval_id)
        except (HTTPException, ValueError) as exc:
            raise ReviewConflictError("source_review_snapshot_unavailable") from exc
        if snapshot_identity(event) != pin:
            raise ReviewConflictError("source_review_snapshot_mismatch")
        result[doc_id] = ApprovedEditorialDocument(
            document_id=doc_id, source_revision=f"document:{event.original_blob_sha256}",
            approval_id=str(event.id), recognized_text=state.original, working_text=event.payload["working"],
            working_sha256=event.payload["working_sha256"], spans=tuple(event.payload["spans"]),
            fidelity=state.fidelity, preparation=state.preparation,
            decision_context=state.decision_context(),
        )
    return result
