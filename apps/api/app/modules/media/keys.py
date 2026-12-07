"""Object key layout for proctoring media.

Keys are deterministic and contain no personal data: only UUIDs, a camera role,
a connection generation and a segment number. A retry hits the same key; the
server decides whether the previous result stands (see the media spec, 5.2-5.3).
"""

from __future__ import annotations

from uuid import UUID

CAMERA_ROLES = ("front", "side")
MAX_SEGMENT_INDEX = 100_000


class MediaKeyError(ValueError):
    """Invalid key input."""


def _role(role: str) -> str:
    if role not in CAMERA_ROLES:
        raise MediaKeyError(f"unknown camera role: {role!r}")
    return role


def _uuid(value: UUID) -> str:
    if not isinstance(value, UUID):
        raise MediaKeyError(f"tenant/session id must be a UUID, got {type(value).__name__}")
    return str(value)


def preparation_prefix(tenant_id: UUID, preparation_id: UUID, role: str) -> str:
    """Trial uploads live outside the session namespace and expire quickly."""

    # ``prep/`` comes first so one bucket lifecycle rule can expire trial
    # uploads across tenants without touching recorded sessions.
    return f"prep/{_uuid(tenant_id)}/{_uuid(preparation_id)}/{_role(role)}"


def session_prefix(tenant_id: UUID, session_id: UUID, role: str, generation: int) -> str:
    if int(generation) < 1:
        raise MediaKeyError("generation starts at 1")
    return f"{_uuid(tenant_id)}/{_uuid(session_id)}/{_role(role)}/{int(generation)}"


def segment_key(
    tenant_id: UUID,
    session_id: UUID,
    role: str,
    generation: int,
    index: int,
) -> str:
    index = int(index)
    if index < 0 or index > MAX_SEGMENT_INDEX:
        raise MediaKeyError(f"segment index out of range: {index}")
    return f"{session_prefix(tenant_id, session_id, role, generation)}/{index:06d}"


def preparation_key(
    tenant_id: UUID,
    preparation_id: UUID,
    role: str,
    index: int,
) -> str:
    index = int(index)
    if index < 0 or index > MAX_SEGMENT_INDEX:
        raise MediaKeyError(f"segment index out of range: {index}")
    return f"{preparation_prefix(tenant_id, preparation_id, role)}/{index:06d}"


def assembled_key(tenant_id: UUID, session_id: UUID, role: str) -> str:
    return f"{_uuid(tenant_id)}/{_uuid(session_id)}/{_role(role)}/assembled.mp4"


def timeline_key(tenant_id: UUID, session_id: UUID, role: str) -> str:
    return f"{_uuid(tenant_id)}/{_uuid(session_id)}/{_role(role)}/timeline.json"
