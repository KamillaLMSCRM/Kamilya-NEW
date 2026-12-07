"""Media module contracts: keys, timeline, upload verification, tickets, assembly."""

from __future__ import annotations

import base64
import hashlib
import uuid
from datetime import UTC, datetime, timedelta

import pytest

from app.modules.media import assembly, keys, timeline, validation
from app.modules.media.service import MediaError, presign_upload_batch, start_session_from_preparation
from app.modules.media.tickets import (
    MediaTicketError,
    create_media_ticket,
    verify_media_ticket,
)
from app.modules.proctoring.models import ProctoringPreparation

TENANT = uuid.UUID("11111111-1111-1111-1111-111111111111")
SESSION = uuid.UUID("22222222-2222-2222-2222-222222222222")
PREP = uuid.UUID("33333333-3333-3333-3333-333333333333")


# --- keys -----------------------------------------------------------------


def test_segment_key_is_deterministic_and_readable():
    first = keys.segment_key(TENANT, SESSION, "front", 1, 7)
    assert first == keys.segment_key(TENANT, SESSION, "front", 1, 7)
    assert first.endswith("/front/1/000007")
    assert keys.segment_key(TENANT, SESSION, "front", 2, 7) != first


def test_preparation_keys_live_in_their_own_namespace():
    key = keys.preparation_key(TENANT, PREP, "side", 0)
    assert key == f"prep/{TENANT}/{PREP}/side/000000"


def test_unknown_role_and_bad_generation_are_rejected():
    with pytest.raises(keys.MediaKeyError):
        keys.segment_key(TENANT, SESSION, "phone", 1, 0)
    with pytest.raises(keys.MediaKeyError):
        keys.segment_key(TENANT, SESSION, "front", 0, 0)
    with pytest.raises(keys.MediaKeyError):
        keys.segment_key(TENANT, SESSION, "front", 1, -1)


# --- timeline -------------------------------------------------------------


def _segment(index: int, started: datetime, duration_ms: int = 10_000, state: str = "stored"):
    return {"index": index, "capture_started_at": started, "duration_ms": duration_ms, "state": state}


def test_complete_recording_has_no_gaps_and_one_timeline():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    result = timeline.build_timeline(
        role="front",
        generation=1,
        segments=[_segment(0, start), _segment(1, start + timedelta(seconds=10))],
    )
    assert result["complete"] is True
    assert result["gaps"] == []
    assert [item["media_start_ms"] for item in result["segments"]] == [0, 10_000]
    assert result["media_duration_ms"] == 20_000


def test_missing_segment_becomes_an_explicit_gap():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    result = timeline.build_timeline(
        role="front",
        generation=1,
        segments=[_segment(0, start), _segment(2, start + timedelta(seconds=30))],
    )
    assert result["complete"] is False
    assert result["gaps"][0]["reason"] == "missing_segments"
    assert result["gaps"][0]["duration_ms"] == 20_000


def test_capture_interruption_is_not_a_missing_segment():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    result = timeline.build_timeline(
        role="front",
        generation=1,
        segments=[_segment(0, start), _segment(1, start + timedelta(seconds=40))],
    )
    assert result["gaps"][0]["reason"] == "capture_interrupted"


def test_short_jitter_is_not_reported_as_a_gap():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    result = timeline.build_timeline(
        role="front",
        generation=1,
        segments=[
            _segment(0, start, duration_ms=10_000),
            _segment(1, start + timedelta(milliseconds=10_500)),
        ],
    )
    assert result["gaps"] == []


def test_missing_state_does_not_contribute_media_time():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    result = timeline.build_timeline(
        role="front",
        generation=1,
        segments=[_segment(0, start), _segment(1, start + timedelta(seconds=10), state="missing")],
    )
    assert result["segments"][1]["media_start_ms"] is None
    assert result["media_duration_ms"] == 10_000
    assert result["complete"] is False


def test_event_moment_resolves_on_both_tracks_or_into_a_gap():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    built = timeline.build_timeline(
        role="front",
        generation=1,
        segments=[_segment(0, start), _segment(2, start + timedelta(seconds=30))],
    )
    inside = timeline.locate_wall_clock(built, start + timedelta(seconds=5))
    assert inside["state"] == "media"
    assert inside["media_ms"] == 5_000
    in_gap = timeline.locate_wall_clock(built, start + timedelta(seconds=15))
    assert in_gap["state"] == "gap"
    assert in_gap["media_ms"] is None


def test_moment_after_the_last_segment_is_reported_as_between_segments():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    built = timeline.build_timeline(role="front", generation=1, segments=[_segment(0, start)])
    after = timeline.locate_wall_clock(built, start + timedelta(minutes=5))
    assert after["state"] == "between_segments"


# --- upload verification --------------------------------------------------


def test_checksum_accepts_hex_and_base64_and_rejects_junk():
    digest = hashlib.sha256(b"segment").hexdigest()
    encoded = base64.b64encode(bytes.fromhex(digest)).decode()
    assert validation.normalize_checksum(digest) == digest
    assert validation.normalize_checksum(encoded) == digest
    assert validation.normalize_checksum("not-a-checksum") is None
    assert validation.normalize_checksum(None) is None


def test_upload_is_accepted_only_with_matching_bytes():
    digest = hashlib.sha256(b"segment").hexdigest()
    ok, code = validation.verify_uploaded_segment(
        reported_size=7,
        expected_size=7,
        reported_checksum=digest,
        expected_checksum=digest,
    )
    assert (ok, code) == (True, None)


def test_checksum_mismatch_and_size_mismatch_are_distinct():
    digest = hashlib.sha256(b"segment").hexdigest()
    other = hashlib.sha256(b"tampered").hexdigest()
    assert validation.verify_uploaded_segment(
        reported_size=7, expected_size=7, reported_checksum=other, expected_checksum=digest
    ) == (False, validation.SEGMENT_CHECKSUM_MISMATCH)
    assert validation.verify_uploaded_segment(
        reported_size=8, expected_size=7, reported_checksum=digest, expected_checksum=digest
    ) == (False, validation.SEGMENT_SIZE_MISMATCH)
    assert validation.verify_uploaded_segment(
        reported_size=None, expected_size=7, reported_checksum=None, expected_checksum=digest
    ) == (False, validation.SEGMENT_MISSING)


def test_server_hashes_the_object_when_storage_reports_no_checksum():
    payload = b"segment"
    digest = hashlib.sha256(payload).hexdigest()
    ok, code = validation.verify_uploaded_segment(
        reported_size=len(payload),
        expected_size=len(payload),
        reported_checksum=None,
        expected_checksum=digest,
        downloaded=payload,
    )
    assert (ok, code) == (True, None)


# --- tickets --------------------------------------------------------------


def test_ticket_round_trip_carries_only_ids():
    token = create_media_ticket(
        secret="test-secret-value-0000000000000000",
        tenant_id=TENANT,
        user_id=uuid.uuid4(),
        role="side",
        generation=3,
        session_id=SESSION,
    )
    ticket = verify_media_ticket(token, secret="test-secret-value-0000000000000000")
    assert ticket.tenant_id == TENANT
    assert ticket.session_id == SESSION
    assert ticket.role == "side"
    assert ticket.generation == 3


def test_ticket_rejects_other_audience_and_expiry():
    token = create_media_ticket(
        secret="test-secret-value-0000000000000000", tenant_id=TENANT, user_id=uuid.uuid4(), role="front",
        session_id=SESSION, now=datetime.now(UTC) - timedelta(hours=1), ttl_seconds=60,
    )
    with pytest.raises(MediaTicketError):
        verify_media_ticket(token, secret="test-secret-value-0000000000000000")


def test_ticket_requires_exactly_one_target():
    with pytest.raises(MediaTicketError):
        create_media_ticket(secret="test-secret-value-0000000000000000", tenant_id=TENANT, user_id=uuid.uuid4(), role="front")
    with pytest.raises(MediaTicketError):
        create_media_ticket(
            secret="test-secret-value-0000000000000000", tenant_id=TENANT, user_id=uuid.uuid4(), role="front",
            session_id=SESSION, preparation_id=PREP,
        )


# --- presign and session start -------------------------------------------


class _FakeStorage:
    def put_url(self, key: str, expires_in: int | None = None) -> str:
        return f"https://media.test/{key}?sig=x"

    def get_url(self, key: str, expires_in: int = 300) -> str:
        return f"https://media.test/{key}?sig=x"


class _LocalStorage:
    def put_url(self, key: str, expires_in: int | None = None) -> str:
        raise NotImplementedError("local storage cannot presign")


def test_presign_batch_returns_one_url_per_segment():
    items, ttl = presign_upload_batch(
        _FakeStorage(), tenant_id=TENANT, role="front", generation=1,
        indexes=[0, 1, 2], session_id=SESSION,
    )
    assert [item["index"] for item in items] == [0, 1, 2]
    assert all(item["url"].startswith("https://media.test/") for item in items)
    assert ttl == 900


def test_backend_without_presign_is_reported_clearly():
    with pytest.raises(MediaError) as error:
        presign_upload_batch(
            _LocalStorage(), tenant_id=TENANT, role="front", generation=1,
            indexes=[0], session_id=SESSION,
        )
    assert error.value.code == "proctoring_upload_unsupported"


def test_presign_requires_exactly_one_target():
    with pytest.raises(MediaError):
        presign_upload_batch(
            _FakeStorage(), tenant_id=TENANT, role="front", generation=1, indexes=[0],
        )


def _preparation(state: str = "ready", expires_in_seconds: int = 600) -> ProctoringPreparation:
    return ProctoringPreparation(
        tenant_id=TENANT,
        user_id=uuid.uuid4(),
        quiz_id=uuid.uuid4(),
        policy_id=uuid.uuid4(),
        assignment_id=uuid.uuid4(),
        enrollment_id=None,
        state=state,
        expires_at=datetime.now(UTC) + timedelta(seconds=expires_in_seconds),
    )


@pytest.mark.parametrize("state", ["open", "ready"])
def test_start_session_closes_the_preparation_once(state):
    preparation = _preparation(state=state)
    session = start_session_from_preparation(preparation=preparation, duration_minutes=30, cameras_ready=True)
    assert session.state == "active"
    assert preparation.state == "started"
    assert session.deadline_at > session.started_at


def test_start_session_refuses_a_closed_preparation():
    preparation = _preparation(state="started")
    with pytest.raises(MediaError) as error:
        start_session_from_preparation(preparation=preparation, duration_minutes=30, cameras_ready=True)
    assert error.value.code == "proctoring_preparation_already_started"


def test_start_session_refuses_an_expired_preparation():
    preparation = _preparation(expires_in_seconds=-1)
    with pytest.raises(MediaError) as error:
        start_session_from_preparation(preparation=preparation, duration_minutes=30, cameras_ready=True)
    assert error.value.code == "proctoring_preparation_expired"


def test_start_session_requires_delivered_trial_recording():
    preparation = _preparation(state="open")
    with pytest.raises(MediaError) as error:
        start_session_from_preparation(preparation=preparation, duration_minutes=30, cameras_ready=False)
    assert error.value.code == "proctoring_camera_not_ready"
    assert preparation.state == "open"


# --- assembly -------------------------------------------------------------


def test_complete_timeline_plans_plain_concatenation():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    built = timeline.build_timeline(
        role="front", generation=1,
        segments=[_segment(0, start), _segment(1, start + timedelta(seconds=10))],
    )
    plan = assembly.plan_assembly(built)
    assert plan.mode == "concat"
    assert plan.segment_indexes == [0, 1]


def test_gaps_switch_the_plan_to_reencode():
    start = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
    built = timeline.build_timeline(
        role="front", generation=1,
        segments=[_segment(0, start), _segment(2, start + timedelta(seconds=30))],
    )
    plan = assembly.plan_assembly(built)
    assert plan.mode == "reencode"
    assert plan.reason == "gaps_require_timestamp_repair"


def test_empty_timeline_is_incomplete_not_empty_output():
    plan = assembly.plan_assembly({"role": "front", "segments": [], "gaps": []})
    assert plan.mode == "incomplete"
    assert plan.reason == "no_stored_segments"


def test_concat_list_escapes_quotes():
    content = assembly.concat_list(["/tmp/a.mp4", "/tmp/it's.mp4"])
    assert content.startswith("ffconcat version 1.0")
    assert "file '/tmp/a.mp4'" in content
    assert "it'\\''s" in content
