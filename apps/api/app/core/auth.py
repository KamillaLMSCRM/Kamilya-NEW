import logging
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from typing import cast
from uuid import UUID, uuid4

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.db import get_db
from app.models.user_roles import UserRole
from app.models.users import User

logger = logging.getLogger(__name__)

settings = get_settings()
security = HTTPBearer(auto_error=False)

ROLES = ["superadmin", "admin", "methodologist", "student"]
TENANT_CONTEXT_UNAVAILABLE = "Tenant security context unavailable"


async def _set_tenant_security_context(db: AsyncSession, tenant_id: str) -> None:
    """Establish the transaction-local tenant RLS context or stop the request."""
    try:
        await db.execute(text("SELECT set_current_tenant(:tid)"), {"tid": tenant_id})
    except Exception:
        logger.exception("Failed to establish tenant database security context")
        # PostgreSQL statement errors leave the transaction aborted. Roll back
        # explicitly so the connection returns to the pool in a clean state.
        try:
            await db.rollback()
        except Exception:
            logger.exception("Failed to roll back rejected tenant-context transaction")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=TENANT_CONTEXT_UNAVAILABLE,
        ) from None


async def _set_user_security_context(db: AsyncSession, user_id: UUID | str) -> None:
    """Bind recipient-scoped RLS to the authenticated database principal."""
    try:
        await db.execute(
            text("SELECT set_config('app.user_id', :user_id, true)"),
            {"user_id": str(user_id)},
        )
    except Exception:
        logger.exception("Failed to establish user database security context")
        try:
            await db.rollback()
        except Exception:
            logger.exception("Failed to roll back rejected user-context transaction")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=TENANT_CONTEXT_UNAVAILABLE,
        ) from None


def _json_safe_jwt_payload(data: dict) -> dict:
    """Normalise a JWT payload so jwt.encode() never trips on UUID.

    `jwt.encode` uses stdlib `json.dumps` under the hood; both stdlib
    json and PyJWT 2.x reject uuid.UUID. We coerce UUID → str (None
    stays None — that's intentional, see superadmin flow which uses
    tenant_id=None).

    IMPORTANT: we do NOT touch datetime values here. The standard JWT
    registered claims `exp` / `iat` / `nbf` are *defined* by RFC 7519
    §4.1 as NumericDate (Unix seconds, integer). PyJWT's
    verify_exp=True calls datetime.fromtimestamp(exp) on whatever value
    is in the payload — a string (from a misguided isoformat() call)
    would raise and produce `InvalidTokenError`, which is exactly what
    happened in the 2026-06-30 R5 bug: every /refresh request failed
    with `Invalid token` because the token was minted seconds earlier
    with `exp` as a string. Callers that want to set `exp` etc. must
    pass int (Unix seconds) or datetime — and we convert datetime to
    int in create_access_token/refresh below. The `iat`/`nbf` etc. set
    by callers (e.g. a tenant_id-as-datetime) would be untouched here
    only if the caller passed a raw string; we trust the documented
    contract and let `create_access_token` own the standard claims.

    Reasoning: callers throughout auth/service.py do `user.tenant_id`
    which is a UUID column. We used to require them to wrap every
    call site with `str(...)`. That's brittle — any new contributor who
    forgets gets a 500. A single guard here at the encode boundary
    enforces the contract once.
    """
    from uuid import UUID

    out: dict = {}
    for k, v in data.items():
        if isinstance(v, UUID):
            out[k] = str(v) if v is not None else None
        elif isinstance(v, dict):
            out[k] = _json_safe_jwt_payload(v)
        elif isinstance(v, (list, tuple)):
            out[k] = [(str(x) if isinstance(x, UUID) else x) for x in v]
        else:
            out[k] = v
    return out


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = _json_safe_jwt_payload(data)
    now = datetime.now(UTC)
    auth_time = int(to_encode.get("auth_time") or now.timestamp())
    session_exp = auth_time + (settings.AUTH_SESSION_MAX_AGE_HOURS * 60 * 60)
    configured_expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    expire = min(configured_expire, datetime.fromtimestamp(session_exp, UTC))
    # Standard JWT claims must be NumericDate (Unix seconds, int) per
    # RFC 7519 §4.1. PyJWT verify_exp calls datetime.fromtimestamp()
    # on these — passing isoformat() strings broke /refresh on 2026-06-30.
    to_encode["exp"] = int(expire.timestamp())
    to_encode["iat"] = int(now.timestamp())
    to_encode["nbf"] = int(now.timestamp())
    # Expose the absolute browser-session deadline to the SPA so an idle,
    # already-rendered page can close itself without waiting for another API
    # request. The server remains authoritative and applies the same deadline
    # to refresh-token rotation.
    to_encode["auth_time"] = auth_time
    to_encode["session_exp"] = session_exp
    to_encode["jti"] = str(uuid4())
    # Access tokens are the only JWTs accepted by get_current_user().  Do not
    # let callers accidentally mint a capability token that is also reusable
    # as a general API credential.
    to_encode["type"] = "access"
    # aud/iss claims — required for validation on decode (see decode_token).
    # Callers may override them via the data dict, but defaults are always set.
    to_encode.setdefault("aud", settings.JWT_AUDIENCE)
    to_encode.setdefault("iss", settings.JWT_ISSUER)
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def create_scoped_token(data: dict, *, token_type: str, expires_delta: timedelta) -> str:
    """Mint a JWT for one narrowly validated capability, never API access."""
    if token_type == "access":
        raise ValueError("Use create_access_token for access credentials")
    to_encode = _json_safe_jwt_payload(data)
    now = datetime.now(UTC)
    to_encode.update(
        {
            "exp": int((now + expires_delta).timestamp()),
            "iat": int(now.timestamp()),
            "nbf": int(now.timestamp()),
            "jti": str(uuid4()),
            "type": token_type,
        }
    )
    to_encode.setdefault("aud", settings.JWT_AUDIENCE)
    to_encode.setdefault("iss", settings.JWT_ISSUER)
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(data: dict) -> str:
    to_encode = _json_safe_jwt_payload(data)
    now = datetime.now(UTC)
    auth_time = int(to_encode.get("auth_time") or now.timestamp())
    absolute_expire = datetime.fromtimestamp(auth_time, UTC) + timedelta(
        hours=settings.AUTH_SESSION_MAX_AGE_HOURS
    )
    configured_expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    expire = min(absolute_expire, configured_expire)
    to_encode["exp"] = int(expire.timestamp())
    to_encode["iat"] = int(now.timestamp())
    to_encode["nbf"] = int(now.timestamp())
    to_encode["auth_time"] = auth_time
    to_encode["jti"] = str(uuid4())
    to_encode["type"] = "refresh"
    to_encode.setdefault("aud", settings.JWT_AUDIENCE)
    to_encode.setdefault("iss", settings.JWT_ISSUER)
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def enforce_refresh_session_age(payload: dict[str, object]) -> None:
    """Reject refresh credentials beyond the original browser login lifetime."""

    auth_time = payload.get("auth_time", payload.get("iat"))
    if not isinstance(auth_time, int | float):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired")
    deadline = float(auth_time) + (settings.AUTH_SESSION_MAX_AGE_HOURS * 60 * 60)
    if datetime.now(UTC).timestamp() >= deadline:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired")


def decode_token(token: str) -> dict:
    """Decode and validate a JWT.

    Defense-in-depth (see audit §4.2):
      - algorithms list is explicit; never includes "none"
      - aud is validated against settings.JWT_AUDIENCE (rejects tokens
        minted by other services that happen to share the same secret)
      - iss is validated against settings.JWT_ISSUER
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
            audience=settings.JWT_AUDIENCE,
            issuer=settings.JWT_ISSUER,
            options={
                "require": ["exp", "iat", "aud", "iss", "sub"],
                "verify_aud": True,
                "verify_iss": True,
                "verify_exp": True,
                "verify_signature": True,
            },
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidAudienceError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token audience")
    except jwt.InvalidIssuerError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token issuer")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    payload = decode_token(token)
    token_type = payload.get("type")
    if token_type not in {"access", "kiosk_access"}:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")
    user_id = payload.get("sub")
    tenant_id = payload.get("tenant_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    # Tenant-scoped and impersonated requests must establish RLS context before
    # any ORM access. A missing function, rejected statement, or unavailable DB
    # is a hard security boundary failure, not a recoverable filtering concern.
    if tenant_id:
        await _set_tenant_security_context(db, tenant_id)

    kiosk_access_kiosk_id: UUID | None = None
    if token_type == "kiosk_access":
        kiosk_id = payload.get("kiosk_id")
        credential_id = payload.get("kiosk_credential_id")
        if payload.get("auth_method") != "kiosk" or not tenant_id or not kiosk_id or not credential_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid kiosk access")
        try:
            kiosk_access_kiosk_id = UUID(kiosk_id)
            credential_uuid = UUID(credential_id)
            tenant_uuid = UUID(tenant_id)
            user_uuid = UUID(user_id)
        except (TypeError, ValueError):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid kiosk access") from None

        from app.models.kiosk_link import KioskLink, KioskUserCredential

        active_kiosk_access = await db.scalar(
            select(KioskUserCredential.id)
            .join(User, User.id == KioskUserCredential.user_id)
            .join(KioskLink, KioskLink.id == kiosk_access_kiosk_id)
            .where(
                KioskUserCredential.id == credential_uuid,
                KioskUserCredential.tenant_id == tenant_uuid,
                KioskUserCredential.user_id == user_uuid,
                KioskUserCredential.revoked_at.is_(None),
                KioskLink.tenant_id == tenant_uuid,
                KioskLink.is_active.is_(True),
                or_(KioskLink.expires_at.is_(None), KioskLink.expires_at > datetime.now(UTC)),
                or_(KioskLink.scope_position_id.is_(None), KioskLink.scope_position_id == User.position_id),
                User.tenant_id == tenant_uuid,
                User.role == "student",
                User.is_active.is_(True),
                User.status == "active",
            )
        )
        if active_kiosk_access is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Kiosk access revoked")

    # Access issued through the no-email assignment flow is revocable.  Bind
    # every request to the still-active credential and enrollment so reissue,
    # expiry, unenrollment, or learner reassignment immediately invalidates an
    # already-exchanged bearer token.
    assignment_access_enrollment_id: UUID | None = None
    if payload.get("auth_method") == "assignment_access":
        credential_id = payload.get("assignment_access_credential_id")
        enrollment_id = payload.get("assignment_access_enrollment_id")
        if not tenant_id or not credential_id or not enrollment_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid assignment access")
        try:
            credential_uuid = UUID(credential_id)
            enrollment_uuid = UUID(enrollment_id)
            tenant_uuid = UUID(tenant_id)
            user_uuid = UUID(user_id)
        except (TypeError, ValueError):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid assignment access") from None
        assignment_access_enrollment_id = enrollment_uuid
        from app.models.assignment_access import AssignmentAccessCredential
        from app.models.enrollment import Enrollment

        active_credential = await db.scalar(
            select(AssignmentAccessCredential.id)
            .join(Enrollment, Enrollment.id == AssignmentAccessCredential.enrollment_id)
            .where(
                AssignmentAccessCredential.id == credential_uuid,
                AssignmentAccessCredential.tenant_id == tenant_uuid,
                AssignmentAccessCredential.user_id == user_uuid,
                AssignmentAccessCredential.enrollment_id == enrollment_uuid,
                AssignmentAccessCredential.revoked_at.is_(None),
                # ``expires_at`` protects only the initial public PIN
                # exchange. New credentials record first_exchanged_at; the
                # fallback keeps short-lived sessions issued before migration
                # 0108 valid until their prior link expiry.
                or_(
                    AssignmentAccessCredential.first_exchanged_at.is_not(None),
                    AssignmentAccessCredential.expires_at > datetime.now(UTC),
                ),
                Enrollment.tenant_id == tenant_uuid,
                Enrollment.user_id == user_uuid,
                # A remote learner must retain the short-lived, exact-
                # enrollment session after completion so the result PDF and
                # certificate can be viewed/downloaded.  Course/quiz/progress
                # mutations keep their own active-enrollment guards, while
                # this authentication seam still enforces credential,
                # tenant, user, policy deadline and explicit revocation.
                Enrollment.status.in_(("enrolled", "in_progress", "completed")),
            )
        )
        if active_credential is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Assignment access revoked")

    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")
    if tenant_id:
        await _set_user_security_context(db, cast(UUID, user.id))

    # Role is always from DB, never from JWT (JWT role is just for fast checks)
    # UNLESS this is an impersonation token — in that case, the real sub is
    # the platform superadmin (tenant_id=NULL), but we want the wrapper to
    # behave like a tenant admin so all the require_tenant_user() checks
    # and ORM filters see the impersonated tenant context.
    if payload.get("impersonated_tenant"):
        if user.role != "superadmin" or user.tenant_id is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid impersonation token",
            )
        impersonated_tenant = UUID(payload["impersonated_tenant"])
        if tenant_id != str(impersonated_tenant):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid impersonation tenant context",
            )
        # Preserve the real platform actor for audit while giving database
        # integrity triggers a non-forgeable marker that this request is an
        # authenticated, exact-tenant impersonation.  Do not set
        # ``app.is_superadmin`` here: that flag is a platform-wide RLS bypass
        # and would defeat the tenant scope established above.
        await db.execute(
            text(
                "SELECT set_config('app.is_impersonating', 'true', true), "
                "set_config('app.impersonating_actor_id', :actor_id, true)"
            ),
            {"actor_id": str(user.id)},
        )
        return _ImpersonatedUser(
            real_user=user,
            tenant_id=impersonated_tenant,
            role=payload.get("impersonated_role", "admin"),
        )

    if user.role == "superadmin" and user.tenant_id is None:
        if tenant_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid platform token tenant context",
            )
        await db.execute(text("SELECT set_config('app.is_superadmin', 'true', true)"))

    active_role = payload.get("active_role")
    if active_role and active_role != user.role:
        assigned = await db.execute(
            select(UserRole.id).where(
                UserRole.user_id == user.id,
                UserRole.tenant_id == user.tenant_id,
                UserRole.role == active_role,
            )
        )
        if assigned.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Selected role is no longer assigned",
            )
        user = _ActiveRoleUser(user, active_role)
    if assignment_access_enrollment_id is not None:
        return _AssignmentAccessUser(user, assignment_access_enrollment_id)
    if kiosk_access_kiosk_id is not None:
        return _KioskAccessUser(user, kiosk_access_kiosk_id)
    return user


class _ActiveRoleUser:
    """Read-only user view with a server-validated active tenant role."""

    __slots__ = ("_user", "role")

    def __init__(self, user: User, role: str):
        self._user = user
        self.role = role

    def __getattr__(self, name):
        return getattr(self._user, name)


class _ImpersonatedUser:
    """Read-only view over a real User with overridden tenant_id and role.

    Used when a platform superadmin impersonates a tenant admin. The real
    sub in the JWT is still the superadmin (so audit log writes identify
    the actual operator), but `user.tenant_id` and `user.role` are
    overridden to the impersonation target so all tenant-scoped ORM
    filters and role checks behave naturally.

    Forwarded attributes: every attribute of the underlying User model is
    available via __getattr__, so endpoints that read `user.id`, `user.foo`
    keep working unchanged.
    """

    __slots__ = ("_user", "tenant_id", "role", "is_impersonating")

    def __init__(self, real_user: User, tenant_id: UUID, role: str):
        self._user = real_user
        self.tenant_id = tenant_id
        self.role = role
        self.is_impersonating = True

    def __getattr__(self, name):
        return getattr(self._user, name)

    def __repr__(self):
        return f"<ImpersonatedUser id={self._user.id} " f"as={self.role} in tenant={self.tenant_id}>"


class _AssignmentAccessUser:
    """A student view carrying the exact enrollment bound into the JWT."""

    __slots__ = ("_user", "assignment_access_enrollment_id")

    def __init__(self, user: User, enrollment_id: UUID):
        self._user = user
        self.assignment_access_enrollment_id = enrollment_id

    def __getattr__(self, name):
        return getattr(self._user, name)


class _KioskAccessUser:
    """A student principal whose session remains bound to an active kiosk."""

    __slots__ = ("_user", "kiosk_access_kiosk_id")

    def __init__(self, user: User, kiosk_id: UUID):
        self._user = user
        self.kiosk_access_kiosk_id = kiosk_id

    def __getattr__(self, name):
        return getattr(self._user, name)


async def get_current_active_user(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is not active")
    # Keep login and read-only public surfaces reachable after trial expiry,
    # but enforce the billing boundary for every role-gated tenant action.
    # Superadmin without a tenant context is intentionally unaffected.
    from app.core.trial_limits import assert_tenant_access

    await assert_tenant_access(db, user.tenant_id)
    return user


def require_role(*allowed_roles: str):
    for role in allowed_roles:
        if role not in ROLES:
            raise ValueError(f"Invalid role: {role}. Allowed: {ROLES}")

    async def role_checker(user: User = Depends(get_current_active_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Requires one of roles: {allowed_roles}")
        return user

    return role_checker


def require_admin(user: User = Depends(require_role("admin", "superadmin"))) -> User:
    return user


async def get_superadmin(user: User = Depends(require_role("superadmin"))) -> User:
    return user


def require_tenant_user() -> Callable[..., Awaitable[User]]:
    """Reject platform superadmin (tenant_id IS NULL) from tenant-level endpoints.

    Most LMS features (courses, users, documents, AI generation) are
    scoped to a tenant. A superadmin who has tenant_id=NULL cannot
    operate on a NULL tenant -- they would either see empty results
    (misleading) or hit FK violations (500s). This dependency gives
    them an explicit 403 with a clear message.

    Superadmin should use the /admin/super/* endpoints instead, which
    explicitly take a tenant_id path param.
    """

    async def checker(
        user: User = Depends(get_current_active_user),
    ) -> User:
        if user.tenant_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "This action requires a tenant context. "
                    "Superadmin should use /admin/super/* endpoints. "
                    "Switch to a tenant user via the Telegram login."
                ),
            )
        return user

    return checker
