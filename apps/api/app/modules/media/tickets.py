"""Media tickets: short-lived, scoped credentials for camera uploads.

A phone opening the capture page has no Kamilya session. It gets a ticket bound
to one session or preparation, one camera role and one generation. The ticket is
a signed JWT with its own audience, so it cannot be replayed as an auth token,
and it carries no personal data beyond UUIDs.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt

MEDIA_AUDIENCE = "kamilya-media"
MEDIA_ISSUER = "kamilya-lms"
DEFAULT_TICKET_TTL_SECONDS = 180


class MediaTicketError(ValueError):
    code = "proctoring_ticket_invalid"


@dataclass(frozen=True)
class MediaTicket:
    tenant_id: UUID
    user_id: UUID
    role: str
    generation: int
    session_id: UUID | None
    preparation_id: UUID | None
    expires_at: datetime


def create_media_ticket(
    *,
    secret: str,
    tenant_id: UUID,
    user_id: UUID,
    role: str,
    generation: int = 1,
    session_id: UUID | None = None,
    preparation_id: UUID | None = None,
    ttl_seconds: int = DEFAULT_TICKET_TTL_SECONDS,
    now: datetime | None = None,
) -> str:
    if bool(session_id) == bool(preparation_id):
        raise MediaTicketError("ticket must target exactly one of session or preparation")
    issued_at = now or datetime.now(UTC)
    payload: dict[str, object] = {
        "tid": str(tenant_id),
        "sub": str(user_id),
        "role": role,
        "gen": int(generation),
        "iss": MEDIA_ISSUER,
        "aud": MEDIA_AUDIENCE,
        "iat": int(issued_at.timestamp()),
        "exp": int((issued_at + timedelta(seconds=ttl_seconds)).timestamp()),
    }
    if session_id is not None:
        payload["sid"] = str(session_id)
    if preparation_id is not None:
        payload["pid"] = str(preparation_id)
    return jwt.encode(payload, secret, algorithm="HS256")


def verify_media_ticket(token: str, *, secret: str) -> MediaTicket:
    try:
        claims = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            audience=MEDIA_AUDIENCE,
            issuer=MEDIA_ISSUER,
        )
    except jwt.PyJWTError as exc:
        raise MediaTicketError("ticket rejected") from exc

    role = claims.get("role")
    if role not in ("front", "side"):
        raise MediaTicketError("ticket role is invalid")
    session_id = claims.get("sid")
    preparation_id = claims.get("pid")
    if bool(session_id) == bool(preparation_id):
        raise MediaTicketError("ticket target is invalid")
    return MediaTicket(
        tenant_id=UUID(str(claims["tid"])),
        user_id=UUID(str(claims["sub"])),
        role=str(role),
        generation=int(claims.get("gen", 1)),
        session_id=UUID(str(session_id)) if session_id else None,
        preparation_id=UUID(str(preparation_id)) if preparation_id else None,
        expires_at=datetime.fromtimestamp(int(claims["exp"]), tz=UTC),
    )
