"""Exercise Staff Sync and OIDC HTTP routes in an owned Supabase DEV schema."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import importlib.util
import json
import os
import secrets
import sys
import traceback
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import httpx
import jwt
from alembic.migration import MigrationContext
from alembic.operations import Operations
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from dev_public_schema_gate import load_dev_environment, resolve_env_file
from kb_rag_isolated_dev_gate import normalize_database_url

ROOT = Path(__file__).resolve().parents[2]
VERSIONS = ROOT / "apps/api/alembic/versions"
ORIGIN = "https://app.qa.example.test"
API = "https://api.qa.example.test"
TABLES = (
    "tenants", "users", "user_roles", "user_sessions", "audit_logs", "positions",
    "position_courses", "organization_course_rules", "courses", "enrollments",
)


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ValueError(code)


def apply_migration(conn, filename: str) -> None:
    spec = importlib.util.spec_from_file_location(filename.removesuffix(".py"), VERSIONS / filename)
    require(spec is not None and spec.loader is not None, "migration_source_missing")
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    with Operations.context(MigrationContext.configure(conn)):
        migration.upgrade()


async def public_revision(conn) -> str:
    return str((await conn.execute(text("SELECT version_num FROM public.alembic_version"))).scalar_one())


async def prepare_scope(owner, schema: str) -> None:
    async with owner.begin() as c:
        await c.execute(text(f'CREATE SCHEMA "{schema}"'))
        await c.execute(text(f'REVOKE ALL ON SCHEMA "{schema}" FROM PUBLIC'))
        await c.execute(text(f'GRANT USAGE ON SCHEMA "{schema}" TO lms_app'))
        await c.execute(text(f'SET LOCAL search_path TO "{schema}", extensions, pg_catalog'))
        statements = []
        for name in TABLES:
            qualified = f'"{schema}".{name}'
            own_column = "id" if name == "tenants" else "tenant_id"
            policy = f"{own_column}=NULLIF(current_setting('app.tenant_id',true),'')::uuid"
            statements.extend((
                f"CREATE TABLE {qualified} (LIKE public.{name} INCLUDING ALL)",
                f"ALTER TABLE {qualified} ENABLE ROW LEVEL SECURITY",
                f"ALTER TABLE {qualified} FORCE ROW LEVEL SECURITY",
                f"CREATE POLICY synthetic_tenant ON {qualified} TO lms_app USING ({policy}) WITH CHECK ({policy})",
                f"GRANT SELECT,INSERT,UPDATE,DELETE ON {qualified} TO lms_app",
            ))
        await c.execute(text("DO $setup$ BEGIN " + "; ".join(statements) + "; END $setup$"))
        await c.execute(text(
            f'CREATE FUNCTION "{schema}".set_current_tenant(tid uuid) RETURNS void '
            "LANGUAGE sql AS $$ SELECT set_config('app.tenant_id',tid::text,true) $$"
        ))
        await c.run_sync(apply_migration, "0132_staff_sync_api.py")
        for name, args in (
            ("validate_staff_sync_identity_ownership", ""),
            ("validate_staff_sync_event_ownership", ""),
            ("lookup_staff_sync_credential", "text"),
        ):
            # Keep all table access by the three original functions inside the copy.
            await c.execute(text(
                f'ALTER FUNCTION "{schema}".{name}({args}) SET search_path TO "{schema}",pg_temp'
            ))
        await c.run_sync(apply_migration, "0199_staff_sync_source_sequence.py")


async def seed(owner, schema: str, fixtures: list[tuple], hash_token) -> None:
    async with owner.begin() as c:
        await c.execute(text(f'SET LOCAL search_path TO "{schema}", extensions, pg_catalog'))
        for tenant, employee, credential, token in fixtures:
            await c.execute(text(
                "INSERT INTO tenants(id, name, slug, status, plan, settings) "
                "VALUES (:tenant,'Connector synthetic DEV',:slug,'active','enterprise','{}')"
            ), {"tenant": tenant, "slug": f"test-{tenant.hex}"})
            await c.execute(text(
                "INSERT INTO users(id,tenant_id,personnel_number,first_name,last_name,email,phone,hire_date,"
                "role,is_active,status) VALUES (:id,:tenant,'0042','Synthetic','Employee',:email,'555010042',"
                "DATE '2025-01-20','student',true,'active')"
            ), {"id": employee, "tenant": tenant, "email": f"{employee.hex}@example.test"})
            await c.execute(text(
                "INSERT INTO staff_sync_credentials(id,tenant_id,name,token_hash) "
                "VALUES (:id,:tenant,'Synthetic connector',:hash)"
            ), {"id": credential, "tenant": tenant, "hash": hash_token(token)})


class TestStateStore:
    def __init__(self):
        self.data: dict[str, str] = {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    async def set(self, key, value, *, ex, nx):
        require(ex == 300 and nx, "incorrect_oidc_state_contract")
        if key in self.data:
            return False
        self.data[key] = value
        return True

    async def getdel(self, key):
        return self.data.pop(key, None)


async def assert_runtime_scope(runtime, schema: str, fixture_a, fixture_b) -> None:
    tenant_a, _, _, _ = fixture_a
    tenant_b, _, _, _ = fixture_b
    async with runtime.begin() as c:
        role = (await c.execute(text(
            "SELECT rolname,rolbypassrls,rolsuper FROM pg_roles WHERE rolname=current_user"
        ))).one()
        require(tuple(role) == ("lms_app", False, False), "unsafe_runtime_role")
        await c.execute(text(f'SET LOCAL search_path TO "{schema}", extensions, pg_catalog'))
        await c.execute(text("SELECT set_current_tenant(:tid)"), {"tid": str(tenant_a)})
        own = (await c.execute(text("SELECT count(*) FROM staff_sync_identities WHERE tenant_id=:t"), {"t": tenant_a})).scalar_one()
        other = (await c.execute(text("SELECT count(*) FROM staff_sync_identities WHERE tenant_id=:t"), {"t": tenant_b})).scalar_one()
        require(own == 1 and other == 0, "staff_sync_force_rls_not_enforced")


async def exercise(runtime, schema: str, fixtures: list[tuple]) -> dict[str, bool]:
    from app.core.db import get_db
    from app.modules.auth import corporate_oidc, router as auth
    from app.modules.auth.browser_session import BrowserSessionPolicy
    from app.modules.staff_sync import router as staff_sync

    tenant_a, user_a, _, token_a = fixtures[0]
    _, user_b, _, token_b = fixtures[1]
    sessions = async_sessionmaker(runtime, expire_on_commit=False)

    async def scratch_db():
        async with sessions() as s:
            await s.execute(text(f'SET LOCAL search_path TO "{schema}", extensions, pg_catalog'))
            await s.execute(text("SET LOCAL lock_timeout='8s'"))
            try:
                yield s
                await s.commit()
            except Exception:
                await s.rollback()
                raise

    app = FastAPI()
    app.include_router(staff_sync.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.dependency_overrides[get_db] = scratch_db
    policy = BrowserSessionPolicy(
        environment="production", deployment_environment="kz-production",
        application_origin=ORIGIN, trusted_origins=[ORIGIN], cookie_profile="same_site",
        cookie_secure=True, allow_legacy_refresh_body=False, refresh_max_age_seconds=3600,
    )
    config = corporate_oidc.CorporateOIDCConfig(
        issuer="https://idp.example.test/tenant", authorization_endpoint="https://idp.example.test/auth",
        token_endpoint="https://idp.example.test/token", jwks_uri="https://idp.example.test/keys",
        client_id="synthetic-only-client", client_secret="synthetic-only-secret",
        tenant_id=tenant_a, subject_links={"fixture-subject": user_a},
    )
    store = TestStateStore()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwks = {"keys": [jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key(), as_dict=True) | {"kid": "fixture-key"}]}
    authorization: dict[str, list[str]] = {}

    def idp(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/keys":
            return httpx.Response(200, json=jwks)
        require(request.url.path == "/token", "unexpected_provider_route")
        submitted = parse_qs(request.content.decode("utf-8"))
        require(submitted["code"] == ["fixture-auth-code"], "unexpected_provider_code")
        verifier = submitted["code_verifier"][0].encode("ascii")
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier).digest()).decode("ascii").rstrip("=")
        require(authorization["code_challenge"] == [challenge], "provider_pkce_challenge_mismatch")
        now = datetime.now(UTC)
        claim = {"iss": config.issuer, "aud": config.client_id, "sub": "fixture-subject",
                 "iat": now, "exp": now + timedelta(minutes=3), "nonce": authorization["nonce"][0]}
        return httpx.Response(200, json={"id_token": jwt.encode(claim, key, algorithm="RS256", headers={"kid": "fixture-key"})})

    path = "/api/v1/integrations/staff-sync/events"
    auth_path = "/api/v1/auth"
    timestamp = datetime.now(UTC).isoformat()
    transport = httpx.ASGITransport(app=app, raise_app_exceptions=True)

    async def emit(client, token, number, *, event_id=None, action="upsert"):
        identifier = event_id or f"event-{number}"
        payload = {
            "event_id": identifier, "source": "1c-hr", "external_employee_id": "fixture-employee",
            "action": action, "effective_at": timestamp, "source_sequence": number,
        }
        if action == "upsert":
            payload["employee"] = {"personnel_number": "0042", "first_name": f"Example-{number}", "last_name": "Employee"}
        return await client.post(path, json=payload, headers={"Authorization": f"Bearer {token}", "Idempotency-Key": identifier})

    async def begin(client):
        result = await client.post(f"{auth_path}/corporate/start", json={"browser_binding": "b" * 64})
        require(result.status_code == 200, "oidc_start_failed")
        authorization.update(parse_qs(urlsplit(result.json()["authorization_url"]).query))
        return {"browser_binding": "b" * 64, "state": authorization["state"][0], "code": "fixture-auth-code"}

    with (
        patch.object(auth, "get_browser_session_policy", return_value=policy),
        patch.object(auth, "configured_provider", return_value=config),
        patch.object(corporate_oidc.Redis, "from_url", return_value=store),
        patch.object(corporate_oidc.httpx, "AsyncClient", side_effect=lambda **kw: AsyncClient(transport=httpx.MockTransport(idp), **kw)),
    ):
        async with (
            AsyncClient(transport=transport, base_url=API, headers={"Origin": ORIGIN}) as client,
            AsyncClient(transport=transport, base_url=API, headers={"Origin": ORIGIN}) as peer,
        ):
            first = await emit(client, token_a, 1)
            require(first.status_code == 200 and first.json()["employee_id"] == str(user_a), "first_event_not_linked")
            gap = await emit(client, token_a, 3)
            require(gap.status_code == 409 and gap.json()["detail"]["code"] == "source_sequence_gap", "gap_not_rejected")
            same = await asyncio.gather(emit(client, token_a, 2), emit(peer, token_a, 2))
            require(all(r.status_code == 200 for r in same), "concurrent_exact_replay_failed")
            require(sorted(r.json()["replayed"] for r in same) == [False, True], "duplicate_event_mutation")
            stale = await emit(client, token_a, 2, event_id="new-id-stale-sequence")
            require(stale.status_code == 409 and stale.json()["detail"]["code"] == "source_sequence_stale", "stale_event_not_rejected")
            require((await emit(client, token_a, 3)).status_code == 200, "gap_recovery_failed")
            other = await emit(peer, token_b, 1)
            require(other.status_code == 200 and other.json()["employee_id"] == str(user_b), "source_identity_crossed_tenants")
            await assert_runtime_scope(runtime, schema, fixtures[0], fixtures[1])

            print("enterprise_dev:staff_sequence_and_isolation_passed", flush=True)

            login_request = await begin(client)
            logged_in = await client.post(f"{auth_path}/corporate/finish", json=login_request)
            require(logged_in.status_code == 200 and logged_in.json()["user"]["user_id"] == str(user_a), "oidc_login_failed")
            cookie = logged_in.headers.get("set-cookie", "").lower()
            require("kamilya_refresh=" in cookie and "httponly" in cookie and "secure" in cookie, "missing_browser_session")
            replay = await client.post(f"{auth_path}/corporate/finish", json=login_request)
            require(replay.status_code == 401, "oidc_callback_replayed")
            refreshed = await client.post(f"{auth_path}/refresh", json={})
            require(refreshed.status_code == 200 and refreshed.json()["user"]["user_id"] == str(user_a), "real_session_refresh_failed")
            print("enterprise_dev:oidc_and_refresh_passed", flush=True)
            ended = await emit(peer, token_a, 4, action="terminate")
            require(ended.status_code == 200 and ended.json()["status"] == "deactivated", "staff_offboarding_failed")
            require((await client.post(f"{auth_path}/refresh", json={})).status_code == 401, "terminated_session_still_valid")
            require((await client.post(f"{auth_path}/corporate/finish", json=await begin(client))).status_code == 401, "inactive_employee_logged_in")
            resumed = await emit(peer, token_a, 5, action="reactivate")
            require(resumed.status_code == 200 and resumed.json()["status"] == "reactivated", "staff_reactivate_failed")

    return {"ordered_staff_updates": True, "concurrent_replay": True, "tenant_isolation": True,
            "oidc_refresh_cookie": True, "live_database_offboarding": True}


async def main() -> None:
    sys.path.insert(0, str(ROOT / "apps/api"))
    os.environ.update(APP_ENV="test", JWT_SECRET=secrets.token_urlsafe(48))
    from app.modules.staff_sync.auth import hash_staff_sync_token

    env, owner_url, _ = load_dev_environment(resolve_env_file(None))
    runtime_url = normalize_database_url(env["DATABASE_URL"])
    engine_options = {"poolclass": NullPool, "hide_parameters": True, "connect_args": {"timeout": 10, "command_timeout": 20}}
    owner, runtime = (create_async_engine(url, **engine_options) for url in (owner_url, runtime_url))
    schema = f"enterprise_proof_{uuid4().hex[:12]}"
    original = None
    created = False
    try:
        async with owner.connect() as c:
            original = await public_revision(c)
            require(original in {"0193", "0198"}, "unexpected_live_dev_revision")
        print("enterprise_dev:preparing_isolated_schema", flush=True)
        await prepare_scope(owner, schema)
        created = True
        fixtures = [(uuid4(), uuid4(), uuid4(), secrets.token_urlsafe(32)) for _ in range(2)]
        print("enterprise_dev:seeding_synthetic_fixtures", flush=True)
        await seed(owner, schema, fixtures, hash_staff_sync_token)
        print("enterprise_dev:checking_api", flush=True)
        evidence = await exercise(runtime, schema, fixtures)
    finally:
        await runtime.dispose()
        try:
            if created:
                async with owner.begin() as c:
                    await c.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
                    leftover = (await c.execute(text("SELECT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname=:s)"), {"s": schema})).scalar_one()
                    require(not leftover, "scratch_cleanup_failed")
                    require(await public_revision(c) == original, "shared_dev_revision_changed")
        finally:
            await owner.dispose()
    print(json.dumps({"schema": "0199", "shared_dev_unchanged": original, "scratch_removed": True, **evidence}, sort_keys=True))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except ValueError as e:
        print(f"enterprise_dev_gate:{e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        original = getattr(getattr(e, "orig", None), "__cause__", None)
        frames = traceback.extract_tb(e.__traceback__)
        diagnostic_frames = [f"{Path(f.filename).name}:{f.lineno}" for f in frames if Path(f.filename).resolve().is_relative_to(ROOT)]
        statement = getattr(e, "statement", "") or ""
        command = statement.splitlines()[0].split()[:3] if statement.strip() else []
        print(
            f"enterprise_dev_gate:{type(e).__name__}"
            f":sqlstate={getattr(original, 'sqlstate', None)}"
            f":table={getattr(original, 'table_name', None)}"
            f":column={getattr(original, 'column_name', None)}"
            f":constraint={getattr(original, 'constraint_name', None)}"
            f":source={diagnostic_frames}:command={command}",
            file=sys.stderr,
        )
        sys.exit(2)
