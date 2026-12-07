import base64
import hashlib
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient, MockTransport, Request, Response
from pydantic import SecretStr

from app.core.auth import decode_token
from app.core.db import get_db
from app.models.tenants import Tenant
from app.models.user_sessions import UserSession
from app.models.users import User
from app.modules.audit.models import AuditLog
from app.modules.auth import corporate_oidc, router
from app.modules.auth.browser_session import BrowserSessionPolicy


@pytest.fixture
def config():
    return corporate_oidc.CorporateOIDCConfig(
        issuer="https://idp.example.test/tenant",
        authorization_endpoint="https://idp.example.test/authorize",
        token_endpoint="https://idp.example.test/token",
        jwks_uri="https://idp.example.test/keys",
        client_id="test-client",
        client_secret=SecretStr("test-only-config-secret"),
        tenant_id=uuid4(),
        subject_links={"employee-subject": uuid4()},
    )


@pytest.fixture(scope="module")
def signing_key():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key, {"keys": [jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key(), as_dict=True) | {"kid": "key1"}]}


@pytest.mark.parametrize(
    "override",
    [
        {},
        {"iss": "https://different.example.test/tenant"},
        {"aud": "other-client"},
        {"sub": "unlinked"},
        {"nonce": "different"},
        {"exp": 1},
        {"aud": ["test-client", "different-client"]},
    ],
)
def test_signed_id_token_only_maps_issuer_audience_nonce_and_link(config, signing_key, override):
    private_key, jwks = signing_key
    now = datetime.now(UTC)
    claims = {
        "iss": config.issuer,
        "aud": config.client_id,
        "sub": "employee-subject",
        "iat": now,
        "exp": now + timedelta(minutes=5),
        "nonce": "expected-nonce",
        "email": "ignored@example.test",
    } | override
    token = jwt.encode(claims, private_key, algorithm="RS256", headers={"kid": "key1"})
    if not override:
        assert corporate_oidc.resolve_linked_user(token, jwks, config, "expected-nonce") == config.subject_links[
            "employee-subject"
        ]
    else:
        with pytest.raises(HTTPException) as caught:
            corporate_oidc.resolve_linked_user(token, jwks, config, "expected-nonce")
        assert caught.value.status_code == 401


@pytest.fixture
def fake_redis(monkeypatch):
    class FakeRedis:
        data: dict[str, str] = {}

        @classmethod
        def from_url(cls, *_args, **_kwargs):
            return cls()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def set(self, key, value, *, ex, nx):
            assert ex == 300 and nx
            self.data[key] = value
            return True

        async def getdel(self, key):
            return self.data.pop(key, None)

    monkeypatch.setattr(corporate_oidc, "Redis", FakeRedis)


@pytest.mark.asyncio
async def test_browser_bound_flow_can_only_be_consumed_once(fake_redis, config):
    redirect_uri = "https://app.example.test/login/corporate"
    location = await corporate_oidc.start_login(config, "a" * 64, redirect_uri)
    params = parse_qs(urlsplit(location).query)
    assert params["code_challenge_method"] == ["S256"]
    assert params["redirect_uri"] == [redirect_uri]
    assert "client_secret" not in params
    state = params["state"][0]
    with pytest.raises(HTTPException):
        await corporate_oidc.consume_login(config, state, "b" * 64, redirect_uri)
    pending = await corporate_oidc.consume_login(config, state, "a" * 64, redirect_uri)
    assert params["nonce"] == [pending.nonce]
    with pytest.raises(HTTPException):
        await corporate_oidc.consume_login(config, state, "a" * 64, redirect_uri)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("linked", 200),
        ("unlinked", 401),
        ("invalid_signature", 401),
        ("foreign_tenant", 401),
        ("inactive", 401),
        ("privileged", 401),
        ("untrusted_origin", 403),
        ("idp_unavailable", 503),
    ],
)
async def test_corporate_http_flow(
    fake_redis, config, signing_key, monkeypatch, case, expected,
):
    private_key, jwks = signing_key
    origin = "https://app.example.test"
    policy = BrowserSessionPolicy(
        environment="production", deployment_environment="kz-production",
        application_origin=origin, trusted_origins=[origin],
        cookie_profile="same_site", cookie_secure=True,
        allow_legacy_refresh_body=False, refresh_max_age_seconds=3600,
    )
    monkeypatch.setattr(router, "get_browser_session_policy", lambda: policy)
    monkeypatch.setattr(router, "configured_provider", lambda: config)

    tenant = Tenant(id=config.tenant_id, name="Synthetic", slug="synthetic", plan="enterprise", status="active")
    user = User(
        id=config.subject_links["employee-subject"], tenant_id=config.tenant_id, role="student",
        is_active=True, status="active", first_name="Synthetic", last_name="Learner",
    )
    if case == "foreign_tenant":
        user.tenant_id = uuid4()
    if case == "inactive":
        user.is_active, user.status = False, "inactive"

    db = AsyncMock()
    db.add = MagicMock()
    db.get.return_value = tenant

    async def select_user(statement):
        sql = str(statement)
        assert "FOR UPDATE" in sql
        assert "users.tenant_id" in sql and "users.is_active IS true" in sql
        params = statement.compile().params
        matched = (
            params["id_1"] == user.id and params["tenant_id_1"] == user.tenant_id
            and params["role_1"] == user.role and params["status_1"] == user.status and user.is_active
        )
        return user if matched else None

    async def execute(statement, params=None):
        result = MagicMock()
        if "set_current_tenant" in str(statement):
            assert params == {"tid": str(config.tenant_id)}
        elif "user_roles" in str(statement):
            result.all.return_value = [("methodologist",)] if case == "privileged" else []
        elif "tenants" in str(statement):
            result.scalar_one_or_none.return_value = tenant
        return result

    db.scalar.side_effect = select_user
    db.execute.side_effect = execute
    authorize: dict[str, list[str]] = {}
    provider_requests: list[str] = []

    def identity_provider(request: Request) -> Response:
        provider_requests.append(request.url.path)
        if request.url.path == "/keys":
            return Response(200, json=jwks)
        assert request.url.path == "/token" and request.method == "POST"
        if case == "idp_unavailable":
            return Response(503)
        received = parse_qs(request.content.decode())
        assert received["code"] == ["test-authorization-code"]
        assert received["redirect_uri"] == [f"{origin}/login/corporate"]
        assert received["client_secret"] == ["test-only-config-secret"]
        verifier = received["code_verifier"][0]
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        assert authorize["code_challenge"] == [challenge]
        now = datetime.now(UTC)
        claims = {
            "iss": config.issuer, "aud": config.client_id,
            "sub": "unlinked-subject" if case == "unlinked" else "employee-subject",
            "iat": now, "exp": now + timedelta(minutes=5), "nonce": authorize["nonce"][0],
            "roles": ["superadmin"],  # The provider cannot assign Kamilya roles.
        }
        signing = rsa.generate_private_key(public_exponent=65537, key_size=2048) if case == "invalid_signature" else private_key
        token = jwt.encode(claims, signing, algorithm="RS256", headers={"kid": "key1"})
        return Response(200, json={"id_token": token})

    def provider_client(**kwargs):
        return AsyncClient(transport=MockTransport(identity_provider), **kwargs)

    monkeypatch.setattr(corporate_oidc.httpx, "AsyncClient", provider_client)
    app = FastAPI()
    app.include_router(router.router, prefix="/api/v1")
    app.dependency_overrides[get_db] = lambda: db
    prefix = "/api/v1/auth/corporate"
    binding = "a" * 64

    async with AsyncClient(transport=ASGITransport(app=app), base_url="https://api.example.test") as client:
        start = await client.post(f"{prefix}/start", json={"browser_binding": binding}, headers={"Origin": origin})
        assert start.status_code == 200
        authorize.update(parse_qs(urlsplit(start.json()["authorization_url"]).query))
        payload = {"browser_binding": binding, "state": authorize["state"][0], "code": "test-authorization-code"}
        finish_origin = "https://untrusted.example.test" if case == "untrusted_origin" else origin
        result = await client.post(f"{prefix}/finish", json=payload, headers={"Origin": finish_origin})
        assert result.status_code == expected

        if case == "linked":
            session = result.json()
            assert session["user"]["user_id"] == str(user.id)
            assert session["user"]["roles"] == ["student"]
            assert decode_token(session["access_token"])["sub"] == str(user.id)
            cookie = result.headers["set-cookie"].lower()
            assert "kamilya_refresh=" in cookie and "httponly" in cookie and "secure" in cookie
            persisted = [call.args[0] for call in db.add.call_args_list]
            assert sum(isinstance(row, UserSession) for row in persisted) == 1
            assert any(isinstance(row, AuditLog) and row.action == "login.corporate_oidc" for row in persisted)
            db.commit.assert_awaited_once()
            replay = await client.post(f"{prefix}/finish", json=payload, headers={"Origin": origin})
            assert replay.status_code == 401
            assert provider_requests == ["/token", "/keys"]
        else:
            assert "kamilya_refresh=" not in result.headers.get("set-cookie", "")
            db.add.assert_not_called()
            db.commit.assert_not_awaited()
