"""Restricted corporate OIDC pilot, using explicitly linked Kamilya users."""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
from dataclasses import asdict, dataclass
from typing import Annotated, Any
from urllib.parse import urlencode, urlsplit
from uuid import UUID

import httpx
import jwt
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator
from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings

FLOW_TTL_SECONDS = 300
Proof = Annotated[str, Field(min_length=43, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")]


class CorporateOIDCConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    jwks_uri: str
    client_id: str = Field(min_length=1)
    client_secret: SecretStr
    tenant_id: UUID
    subject_links: dict[str, UUID]

    @field_validator("issuer", "authorization_endpoint", "token_endpoint", "jwks_uri")
    @classmethod
    def require_https(cls, value: str) -> str:
        parsed = urlsplit(value)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.fragment
            or parsed.query
            or any(char.isspace() for char in value)
        ):
            raise ValueError("OIDC endpoints must be explicit HTTPS URLs")
        return value


class CorporateOIDCStart(BaseModel):
    model_config = ConfigDict(extra="forbid")
    browser_binding: Proof


class CorporateOIDCFinish(CorporateOIDCStart):
    state: Proof
    code: str = Field(min_length=1, max_length=8192)


@dataclass(frozen=True)
class PendingLogin:
    nonce: str
    verifier: str
    redirect_uri: str
    issuer: str
    client_id: str
    tenant_id: str


def configured_provider() -> CorporateOIDCConfig | None:
    raw = get_settings().AUTH_CORPORATE_OIDC_CONFIG.get_secret_value()
    if not raw:
        return None
    try:
        config = CorporateOIDCConfig.model_validate_json(raw)
    except ValidationError:
        return None
    if not config.subject_links or not config.client_secret.get_secret_value():
        return None
    return config


def _store_key(state: str, browser_binding: str) -> str:
    binding_digest = hashlib.sha256(f"{state}:{browser_binding}".encode("ascii")).hexdigest()
    return f"auth:corporate_oidc:{binding_digest}"


def _provider_unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail={"code": "corporate_login_unavailable"})


def _login_denied() -> HTTPException:
    return HTTPException(status_code=401, detail={"code": "corporate_login_denied"})


async def start_login(
    config: CorporateOIDCConfig, browser_binding: str, redirect_uri: str,
) -> str:
    state = secrets.token_urlsafe(32)
    pending = PendingLogin(
        nonce=secrets.token_urlsafe(32),
        verifier=secrets.token_urlsafe(48),
        redirect_uri=redirect_uri,
        issuer=config.issuer,
        client_id=config.client_id,
        tenant_id=str(config.tenant_id),
    )
    challenge = base64.urlsafe_b64encode(hashlib.sha256(pending.verifier.encode("ascii")).digest())
    try:
        async with Redis.from_url(
            get_settings().REDIS_URL, decode_responses=True,
            socket_connect_timeout=2, socket_timeout=2,
        ) as redis:
            stored = await redis.set(
                _store_key(state, browser_binding), json.dumps(asdict(pending)),
                ex=FLOW_TTL_SECONDS, nx=True,
            )
    except RedisError:
        raise _provider_unavailable() from None
    if not stored:
        raise _provider_unavailable()
    params = {
        "scope": "openid",
        "response_type": "code",
        "response_mode": "query",
        "client_id": config.client_id,
        "redirect_uri": redirect_uri,
        "nonce": pending.nonce,
        "state": state,
        "code_challenge": challenge.decode("ascii").rstrip("="),
        "code_challenge_method": "S256",
    }
    return f"{config.authorization_endpoint}?{urlencode(params)}"


async def consume_login(
    config: CorporateOIDCConfig, state: str, browser_binding: str, redirect_uri: str,
) -> PendingLogin:
    try:
        async with Redis.from_url(
            get_settings().REDIS_URL, decode_responses=True,
            socket_connect_timeout=2, socket_timeout=2,
        ) as redis:
            raw = await redis.getdel(_store_key(state, browser_binding))
    except RedisError:
        raise _provider_unavailable() from None
    if not raw:
        raise _login_denied()
    try:
        pending = PendingLogin(**json.loads(raw))
    except (TypeError, ValueError):
        raise _login_denied() from None
    if (
        pending.redirect_uri != redirect_uri
        or pending.issuer != config.issuer
        or pending.client_id != config.client_id
        or pending.tenant_id != str(config.tenant_id)
    ):
        raise _login_denied()
    return pending


def resolve_linked_user(
    id_token: str, jwks: dict[str, Any], config: CorporateOIDCConfig, nonce: str,
) -> UUID:
    try:
        header = jwt.get_unverified_header(id_token)
        kid = header.get("kid")
        if not isinstance(kid, str) or not kid or header.get("alg") != "RS256":
            raise ValueError("Unsupported signing key")
        keys = [
            key for key in jwks["keys"]
            if key.get("kid") == kid and key.get("use", "sig") == "sig"
        ]
        if len(keys) != 1:
            raise ValueError("No unique signing key")
        key = jwt.PyJWK.from_dict(keys[0], algorithm="RS256")
        claims = jwt.decode(
            id_token, key, algorithms=["RS256"], issuer=config.issuer, audience=config.client_id,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "nonce"]}, leeway=30,
        )
        audiences = claims["aud"]
        authorized_party = claims.get("azp")
        if isinstance(audiences, list) and len(audiences) > 1 and not authorized_party:
            raise ValueError("Missing authorized party")
        if authorized_party is not None and authorized_party != config.client_id:
            raise ValueError("Invalid authorized party")
        if claims["nonce"] != nonce:
            raise ValueError("Invalid nonce")
        return config.subject_links[claims["sub"]]
    except (jwt.PyJWTError, AttributeError, KeyError, TypeError, ValueError):
        raise _login_denied() from None


async def exchange_code(
    config: CorporateOIDCConfig, pending: PendingLogin, code: str,
) -> UUID:
    try:
        async with httpx.AsyncClient(timeout=8, follow_redirects=False) as client:
            token_response = await client.post(
                config.token_endpoint,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "client_id": config.client_id,
                    "client_secret": config.client_secret.get_secret_value(),
                    "redirect_uri": pending.redirect_uri,
                    "code_verifier": pending.verifier,
                },
            )
            if token_response.status_code in (400, 401):
                raise _login_denied()
            token_response.raise_for_status()
            id_token = token_response.json()["id_token"]
            if not isinstance(id_token, str) or not id_token or len(id_token) > 32768:
                raise _login_denied()
            key_response = await client.get(config.jwks_uri)
            key_response.raise_for_status()
            jwks = key_response.json()
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        raise _provider_unavailable() from None
    return resolve_linked_user(id_token, jwks, config, pending.nonce)
