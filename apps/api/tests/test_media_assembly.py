"""Assembly must not trust the store: it re-checks bytes against the confirmation.

The DEV media store (Garage) has no conditional write, so a late PUT for an
already confirmed index can replace the object. That must surface as a failed
assembly, never as a silently wrong recording.
"""

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from app.modules.media.assembly_runner import assemble_track

TENANT = uuid.uuid4()
SESSION = uuid.uuid4()


class FakeStorage:
    def __init__(self) -> None:
        self.puts: list[tuple[str, bytes, str]] = []

    def get_url(self, key: str, expires_in: int = 300) -> str:
        return f"https://media.test/{key}"

    def put_bytes(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        self.puts.append((key, data, content_type))
        return key


def _segments(payload: bytes) -> list[SimpleNamespace]:
    return [
        SimpleNamespace(
            segment_index=0,
            generation=1,
            state="stored",
            capture_started_at=datetime(2026, 12, 7, 9, 0, tzinfo=UTC),
            duration_ms=8_000,
            sha256=hashlib.sha256(payload).hexdigest(),
        )
    ]


def _client(payload: bytes) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=payload)

    return httpx.Client(transport=httpx.MockTransport(handler))


def _runner(args: list[str], **_kwargs: object) -> SimpleNamespace:
    Path(args[-1]).write_bytes(b"assembled")
    return SimpleNamespace(returncode=0, stderr=b"")


def test_assembly_accepts_segments_that_match_the_confirmation() -> None:
    payload = b"segment-bytes"
    storage = FakeStorage()

    result = assemble_track(
        storage=storage,
        tenant_id=TENANT,
        session=SimpleNamespace(id=SESSION),
        segments=_segments(payload),
        role="front",
        runner=_runner,
        client=_client(payload),
    )

    assert result["assembled"] is True
    assert result["segments"] == 1
    assert [content_type for _, _, content_type in storage.puts] == [
        "video/mp4",
        "application/json",
    ]


def test_assembly_rejects_a_segment_overwritten_after_confirmation() -> None:
    with pytest.raises(RuntimeError, match="drifted"):
        assemble_track(
            storage=FakeStorage(),
            tenant_id=TENANT,
            session=SimpleNamespace(id=SESSION),
            segments=_segments(b"confirmed-bytes"),
            role="front",
            runner=_runner,
            client=_client(b"something-else"),
        )
