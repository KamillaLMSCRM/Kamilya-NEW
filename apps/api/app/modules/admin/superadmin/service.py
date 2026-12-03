"""Business logic for superadmin tenant + admin management."""
from __future__ import annotations

import logging
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import argon2
from sqlalchemy import desc, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.tenants import Tenant, TenantLead, TenantUsage
from app.models.user_roles import UserRole
from app.models.users import User, UserInvitation
from app.modules.admin.superadmin.schemas import (
    AdminCreate,
    AdminUpdate,
    TenantCreate,
    TenantLeadInfo,
    TenantStats,
    TenantUpdate,
    TenantUsageInfo,
)
from app.modules.users.invitations_service import _build_invite_url

logger = logging.getLogger(__name__)
_ph = argon2.PasswordHasher()


# Roles a superadmin can grant via the admin-management UI. We do NOT
# allow creating *other* superadmins from here — that's a deliberate
# privilege-escalation guard. Use direct DB access for that.
GRANTABLE_ROLES = {"admin", "methodologist"}

# Enrollment references deliberately RESTRICT release deletion. Remove the
# exact tenant's enrollment children and rows before the privileged release
# purge; never weaken those FKs or immutable-release guards to make it fit.
TENANT_ENROLLMENT_DELETE_SQL = [
    "DELETE FROM practice_observations WHERE tenant_id = :tenant_id",
    "DELETE FROM quiz_variant_attempts WHERE tenant_id = :tenant_id",
    "DELETE FROM quiz_attempts WHERE tenant_id = :tenant_id",
    "DELETE FROM certificates WHERE tenant_id = :tenant_id",
    "DELETE FROM progress WHERE tenant_id = :tenant_id",
    "DELETE FROM enrollments WHERE tenant_id = :tenant_id",
]

TENANT_DELETE_SQL = [
    # Standalone evidence is removed only by the existing explicit whole-tenant
    # deletion flow; methodologist/student DELETE is denied by the RLS policies.
    "DELETE FROM knowledge_check_attempts WHERE tenant_id = :tenant_id",
    "DELETE FROM knowledge_check_assignments WHERE tenant_id = :tenant_id",
    "DELETE FROM knowledge_checks WHERE tenant_id = :tenant_id",
    """
    DELETE FROM quiz_choices
    WHERE question_id IN (
        SELECT q.id FROM questions q
        JOIN quizzes z ON z.id = q.quiz_id
        WHERE z.tenant_id = :tenant_id
    )
    """,
    """
    DELETE FROM questions
    WHERE quiz_id IN (SELECT id FROM quizzes WHERE tenant_id = :tenant_id)
    """,
    """
    DELETE FROM content_blocks
    WHERE lesson_id IN (SELECT id FROM lessons WHERE tenant_id = :tenant_id)
    """,
    "DELETE FROM quiz_assignments WHERE tenant_id = :tenant_id",
    "DELETE FROM position_quizzes WHERE tenant_id = :tenant_id",
    "DELETE FROM position_courses WHERE tenant_id = :tenant_id",
    "DELETE FROM department_courses WHERE tenant_id = :tenant_id",
    "DELETE FROM position_jd_versions WHERE tenant_id = :tenant_id",
    "DELETE FROM document_change_reviews WHERE tenant_id = :tenant_id",
    "DELETE FROM document_source_policies WHERE tenant_id = :tenant_id",
    "DELETE FROM quizzes WHERE tenant_id = :tenant_id",
    "DELETE FROM ai_lesson_dialogue_exchanges WHERE tenant_id = :tenant_id",
    "DELETE FROM lessons WHERE tenant_id = :tenant_id",
    "DELETE FROM modules WHERE tenant_id = :tenant_id",
    "DELETE FROM courses WHERE tenant_id = :tenant_id",
    "DELETE FROM documents WHERE tenant_id = :tenant_id",
    "DELETE FROM generated_content WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_document_plans WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_document_dialogue_exchanges WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_document_dialogues WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_lesson_correction_accounting WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_lesson_correction_applications WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_lesson_correction_plans WHERE tenant_id = :tenant_id",
    "DELETE FROM ai_jobs WHERE tenant_id = :tenant_id",
    "DELETE FROM kiosk_links WHERE tenant_id = :tenant_id",
    "DELETE FROM tenant_integrations_audit WHERE tenant_id = :tenant_id",
    "DELETE FROM tenant_integrations WHERE tenant_id = :tenant_id",
    "DELETE FROM tenant_llm_usage WHERE tenant_id = :tenant_id",
    "DELETE FROM tenant_settings WHERE tenant_id = :tenant_id",
    "DELETE FROM provider_keys WHERE tenant_id = :tenant_id",
    "DELETE FROM user_sessions WHERE tenant_id = :tenant_id",
    "DELETE FROM user_invitations WHERE tenant_id = :tenant_id",
    "DELETE FROM user_roles WHERE tenant_id = :tenant_id",
    "DELETE FROM workbench_assignment_plans WHERE tenant_id = :tenant_id",
    "DELETE FROM registration_legal_acceptances WHERE tenant_id = :tenant_id",
    "DELETE FROM users WHERE tenant_id = :tenant_id",
    # positions.tenant_id has no cascading tenant FK. Remove the exact owned
    # rows explicitly after their user/rule children, before the hierarchy.
    "DELETE FROM positions WHERE tenant_id = :tenant_id",
    "DELETE FROM departments WHERE tenant_id = :tenant_id",
    "DELETE FROM tenant_usage WHERE tenant_id = :tenant_id",
    "DELETE FROM tenant_leads WHERE tenant_id = :tenant_id",
    "DELETE FROM tenants WHERE id = :tenant_id",
]


class SuperadminService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Tenants ────────────────────────────────────────────────────

    async def list_tenants(
        self, search: str | None = None, limit: int = 100, offset: int = 0
    ) -> tuple[list[Tenant], int]:
        """List tenants with optional name/slug search.

        Returns (tenants, total_count). total is computed via a separate
        COUNT(*) so the list query stays simple.
        """
        base_query = select(Tenant)
        if search:
            like = f"%{search.lower()}%"
            base_query = base_query.where(
                func.lower(Tenant.name).like(like)
                | func.lower(Tenant.slug).like(like)
            )

        # Total count
        count_q = select(func.count()).select_from(base_query.subquery())
        total = (await self.db.execute(count_q)).scalar() or 0

        # Page
        page_q = base_query.order_by(Tenant.created_at.desc()).offset(offset).limit(limit)
        result = await self.db.execute(page_q)
        return list(result.scalars().all()), int(total)

    async def get_tenant(self, tenant_id: uuid.UUID) -> Tenant | None:
        return await self.db.get(Tenant, tenant_id)

    async def get_tenant_stats(self, tenant_id: uuid.UUID) -> TenantStats:
        """Aggregate per-tenant usage counters."""
        # Users
        user_count_q = select(func.count(User.id)).where(User.tenant_id == tenant_id)
        active_user_q = user_count_q.where(User.is_active.is_(True))
        admin_role_q = user_count_q.where(User.role.in_(["admin", "methodologist"]))
        user_count = (await self.db.execute(user_count_q)).scalar() or 0
        active_user_count = (await self.db.execute(active_user_q)).scalar() or 0
        admin_count = (await self.db.execute(admin_role_q)).scalar() or 0

        # Courses, documents, enrollments, last activity
        from app.models.courses import Course
        from app.models.document import Document
        from app.models.enrollment import Enrollment

        course_count_q = select(func.count(Course.id)).where(Course.tenant_id == tenant_id)
        published_count_q = course_count_q.where(Course.status == "published")
        doc_count_q = select(func.count(Document.id)).where(Document.tenant_id == tenant_id)
        enr_count_q = select(func.count(Enrollment.id)).where(Enrollment.tenant_id == tenant_id)
        last_login_q = select(func.max(User.last_login)).where(User.tenant_id == tenant_id)

        course_count = (await self.db.execute(course_count_q)).scalar() or 0
        published_count = (await self.db.execute(published_count_q)).scalar() or 0
        doc_count = (await self.db.execute(doc_count_q)).scalar() or 0
        enr_count = (await self.db.execute(enr_count_q)).scalar() or 0
        last_activity = (await self.db.execute(last_login_q)).scalar()

        return TenantStats(
            user_count=int(user_count),
            active_user_count=int(active_user_count),
            admin_count=int(admin_count),
            course_count=int(course_count),
            published_course_count=int(published_count),
            document_count=int(doc_count),
            enrollment_count=int(enr_count),
            last_activity_at=last_activity,
        )

    async def get_tenant_usage(self, tenant_id: uuid.UUID) -> TenantUsageInfo:
        tenant = await self.db.get(Tenant, tenant_id)
        if tenant is None:
            raise LookupError(f"Tenant {tenant_id} not found")
        settings: dict[str, Any] = tenant.settings if isinstance(tenant.settings, dict) else {}
        trial_limits = settings.get("trial_limits")
        limits = trial_limits if isinstance(trial_limits, dict) else {}

        def optional_limit(key: str, fallback: int | None = None) -> int | None:
            value = limits.get(key, fallback)
            return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else fallback

        usage = await self.db.get(TenantUsage, tenant_id)
        return TenantUsageInfo(
            ai_course_generations_used=int((usage.ai_course_generations_used if usage else 0) or 0),
            ai_course_generations_limit=optional_limit("ai_course_generations_limit"),
            jd_course_generations_used=int((usage.jd_course_generations_used if usage else 0) or 0),
            jd_course_generations_limit=optional_limit("jd_course_generations_limit"),
            active_students_count_snapshot=int((usage.active_students_count_snapshot if usage else 0) or 0),
            active_students_limit=optional_limit("max_students", cast(int | None, tenant.max_users)),
            system_users_count_snapshot=int((usage.system_users_count_snapshot if usage else 0) or 0),
            system_users_limit=optional_limit("system_users_limit"),
            updated_at=usage.updated_at if usage else None,
        )

    async def get_latest_lead(self, tenant_id: uuid.UUID) -> TenantLeadInfo | None:
        result = await self.db.execute(
            select(TenantLead)
            .where(TenantLead.tenant_id == tenant_id)
            .order_by(desc(TenantLead.created_at))
            .limit(1)
        )
        lead = result.scalar_one_or_none()
        if lead is None:
            return None
        return TenantLeadInfo.model_validate(lead)

    async def _unique_slug(self, requested_slug: str) -> str:
        base = requested_slug.strip("-")[:60] or "tenant"
        candidate = base
        suffix = 0
        while True:
            exists = (
                await self.db.execute(select(Tenant.id).where(Tenant.slug == candidate))
            ).scalar_one_or_none()
            if exists is None:
                return candidate
            suffix += 1
            if suffix > 99:
                raise ValueError(f"Could not find a free slug for '{requested_slug}'")
            candidate = f"{base}-{suffix}"

    async def create_tenant(self, payload: TenantCreate) -> Tenant:
        # Slug uniqueness is enforced by DB unique index; catch and re-raise.
        now = datetime.now(UTC).replace(microsecond=0)
        slug = await self._unique_slug(payload.slug)
        settings = {
            **(payload.notes and {"superadmin_notes": payload.notes} or {}),
            "trial_limits": {
                "ai_course_generations_limit": 1,
                "jd_course_generations_limit": 1,
                "max_students": payload.max_users or 10,
                "system_users_limit": 3,
                "trial_days": 14,
            },
            "telegram_bot_mode": "shared",
        }
        tenant = Tenant(
            name=payload.name,
            slug=slug,
            plan=payload.plan,
            status=payload.status,
            is_demo=payload.is_demo,
            is_financial_organization=payload.is_financial_organization,
            trial_started_at=now if payload.status == "trial" or payload.plan == "trial" else None,
            trial_ends_at=payload.trial_ends_at,
            paid_until=payload.paid_until,
            max_users=payload.max_users,
            max_courses_per_month=payload.max_courses_per_month,
            notes=payload.notes,
            billing_contact_email=payload.first_admin.email if payload.first_admin else None,
            billing_company_name=payload.name,
            settings=settings,
        )
        self.db.add(tenant)
        try:
            await self.db.flush()
        except IntegrityError as e:
            raise ValueError(f"Slug '{slug}' is already taken") from e
        logger.info("superadmin.tenant.created id=%s slug=%s", tenant.id, tenant.slug)
        return tenant

    async def create_tenant_wizard(
        self, payload: TenantCreate, superadmin_id: uuid.UUID
    ) -> tuple[Tenant, User | None, UserInvitation | None, str | None]:
        """Create tenant plus optional first admin in one transaction."""
        tenant = await self.create_tenant(payload)
        await self.db.execute(
            text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
            {"tenant_id": str(tenant.id)},
        )

        usage = TenantUsage(
            tenant_id=tenant.id,
            active_students_count_snapshot=0,
            system_users_count_snapshot=1 if payload.first_admin else 0,
        )
        self.db.add(usage)

        admin: User | None = None
        invite: UserInvitation | None = None
        invite_url: str | None = None
        if payload.first_admin:
            admin, invite = await self.create_admin(
                tenant.id, payload.first_admin, superadmin_id=superadmin_id, commit=False
            )
            if invite:
                settings = get_settings()
                invite_url = _build_invite_url(invite.token, getattr(settings, "PUBLIC_URL", None))

        return tenant, admin, invite, invite_url

    async def update_tenant(
        self, tenant_id: uuid.UUID, payload: TenantUpdate
    ) -> Tenant:
        tenant = await self.db.get(Tenant, tenant_id)
        if tenant is None:
            raise LookupError(f"Tenant {tenant_id} not found")

        changes: dict = {}
        for field in (
            "name", "slug", "status", "plan", "trial_ends_at", "paid_until",
            "max_users", "max_courses_per_month", "notes", "settings",
            "is_demo", "is_financial_organization",
        ):
            new_value = getattr(payload, field)
            if new_value is not None and getattr(tenant, field) != new_value:
                changes[field] = {"from": getattr(tenant, field), "to": new_value}
                setattr(tenant, field, new_value)

        if not changes:
            return tenant
        try:
            await self.db.flush()
        except IntegrityError as e:
            raise ValueError(f"Slug '{payload.slug}' is already taken") from e
        logger.info(
            "superadmin.tenant.updated id=%s changes=%s", tenant.id, list(changes.keys())
        )
        return tenant

    async def delete_tenant(self, tenant_id: uuid.UUID) -> Tenant:
        tenant = await self.db.get(Tenant, tenant_id)
        if tenant is None:
            raise LookupError(f"Tenant {tenant_id} not found")

        await self.db.execute(
            text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
            {"tenant_id": str(tenant_id)},
        )
        deleted_snapshot = Tenant(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=tenant.status,
            plan=tenant.plan,
            trial_started_at=tenant.trial_started_at,
            trial_ends_at=tenant.trial_ends_at,
            paid_until=tenant.paid_until,
            max_users=tenant.max_users,
            max_courses_per_month=tenant.max_courses_per_month,
            billing_contact_email=tenant.billing_contact_email,
            billing_company_name=tenant.billing_company_name,
            billing_identifier=tenant.billing_identifier,
            notes=tenant.notes,
            settings=tenant.settings,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )
        await self.db.execute(
            text(
                "SELECT public.superadmin_purge_tenant_learning_reminders("
                ":tenant_id, :confirm_slug)"
            ),
            {"tenant_id": str(tenant_id), "confirm_slug": tenant.slug},
        )
        await self.db.execute(
            text(
                "SELECT public.superadmin_purge_tenant_course_approval("
                ":tenant_id, :confirm_slug)"
            ),
            {"tenant_id": str(tenant_id), "confirm_slug": tenant.slug},
        )
        await self.db.execute(
            text("SELECT public.superadmin_purge_tenant_enrollment_access(:tenant_id, :confirm_slug)"),
            {"tenant_id": str(tenant_id), "confirm_slug": tenant.slug},
        )
        for statement in await self._tenant_delete_statements(TENANT_ENROLLMENT_DELETE_SQL):
            await self.db.execute(text(statement), {"tenant_id": str(tenant_id)})
        await self.db.execute(
            text(
                "SELECT public.superadmin_purge_tenant_content_releases("
                ":tenant_id, :confirm_slug)"
            ),
            {"tenant_id": str(tenant_id), "confirm_slug": tenant.slug},
        )
        # Audit rows remain append-only for normal lms_app operations.  The
        # migration-owned SECURITY DEFINER is the sole bounded deletion seam:
        # it requires the active platform-superadmin context and exact slug.
        await self.db.execute(
            text(
                "SELECT public.superadmin_purge_tenant_audit_logs("
                ":tenant_id, :confirm_slug)"
            ),
            {"tenant_id": str(tenant_id), "confirm_slug": tenant.slug},
        )
        statements = await self._tenant_delete_statements()
        for statement in statements:
            await self.db.execute(text(statement), {"tenant_id": str(tenant_id)})
        await self.db.commit()
        logger.warning(
            "superadmin.tenant.deleted id=%s slug=%s",
            deleted_snapshot.id,
            deleted_snapshot.slug,
        )
        return deleted_snapshot

    async def _tenant_delete_statements(self, candidates: list[str] | None = None) -> list[str]:
        result = await self.db.execute(
            text(
                """
                SELECT table_name, column_name
                FROM information_schema.columns
                WHERE table_schema = current_schema()
                """
            )
        )
        columns_by_table: dict[str, set[str]] = {}
        for table_name, column_name in result:
            columns_by_table.setdefault(table_name, set()).add(column_name)

        statements: list[str] = []
        for statement in TENANT_DELETE_SQL if candidates is None else candidates:
            stripped = statement.strip()
            table_name = stripped.split()[2]
            table_columns = columns_by_table.get(table_name)
            if table_columns is None:
                logger.warning("superadmin.tenant.delete.skip_missing_table table=%s", table_name)
                continue
            if "WHERE tenant_id" in stripped and "tenant_id" not in table_columns:
                logger.warning("superadmin.tenant.delete.skip_missing_tenant_id table=%s", table_name)
                continue
            statements.append(statement)
        return statements

    # ── Admins (per-tenant users) ──────────────────────────────────

    async def list_admins(self, tenant_id: uuid.UUID) -> list[User]:
        """List users in a tenant that have elevated roles."""
        result = await self.db.execute(
            select(User)
            .where(
                User.tenant_id == tenant_id,
                User.role.in_(["admin", "methodologist"]),
            )
            .order_by(User.created_at.asc())
        )
        return list(result.scalars().all())

    async def create_admin(
        self,
        tenant_id: uuid.UUID,
        payload: AdminCreate,
        superadmin_id: uuid.UUID,
        *,
        commit: bool = True,
    ) -> tuple[User, UserInvitation | None]:
        """Add a user with an admin role to a tenant.

        Returns (user, invite_or_none). If `send_invite` is True and
        `email` is set, a UserInvitation row is also created so the new
        admin can set their password via the standard invite flow.
        """
        if payload.role not in GRANTABLE_ROLES:
            raise ValueError(
                f"Cannot grant role '{payload.role}' from superadmin UI"
            )

        # Keep all tenant-owned writes in the caller's current transaction.
        # Platform-superadmin auth sets only app.is_superadmin; FORCE RLS on
        # users, user_roles and audit_logs still requires the exact tenant.
        await self.bind_tenant_context(tenant_id)

        # Idempotent: if a user with this email or telegram_id already
        # exists in this tenant, promote them rather than error.
        existing = await self._find_existing_user(tenant_id, payload)
        if existing is not None:
            existing.role = payload.role
            existing.is_active = payload.is_active
            existing.first_name = payload.first_name
            existing.last_name = payload.last_name
            # Update telegram_id if it was provided and missing.
            if payload.telegram_id and not existing.telegram_id:
                existing.telegram_id = payload.telegram_id
            await self._sync_user_role(existing.id, tenant_id, payload.role)
            if commit:
                await self.db.flush()
                await self.db.refresh(existing)
                await self.db.commit()
            else:
                await self.db.flush()
            logger.info(
                "superadmin.admin.promoted id=%s tenant=%s role=%s",
                existing.id, tenant_id, payload.role,
            )
            return existing, None

        # Build a temp password — only used if email is set; otherwise
        # the user logs in via Telegram and the hash is just a placeholder.
        temp_pw = secrets.token_urlsafe(16) if payload.email else "telegram-only"

        user = User(
            tenant_id=tenant_id,
            email=payload.email,
            telegram_id=payload.telegram_id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            role=payload.role,
            is_active=payload.is_active,
            status="active",
            password_hash=_ph.hash(temp_pw),
        )
        self.db.add(user)
        await self.db.flush()
        await self._sync_user_role(user.id, tenant_id, payload.role)

        invite: UserInvitation | None = None
        if payload.send_invite and payload.email:
            # Use tenant's invite expiry default (3 days).
            invite = UserInvitation(
                tenant_id=tenant_id,
                email=payload.email,
                first_name=payload.first_name,
                last_name=payload.last_name,
                role=payload.role,
                invited_by=superadmin_id,
                token=secrets.token_urlsafe(32),
                status="pending",
                expires_at=datetime.now(UTC).replace(microsecond=0)
                + timedelta(days=3),
            )
            self.db.add(invite)

        if commit:
            # Refresh while the transaction-local tenant context established
            # by _sync_user_role is still active.  Committing first clears
            # app.tenant_id and makes FORCE RLS hide this tenant user from the
            # subsequent SELECT used by AsyncSession.refresh().
            await self.db.flush()
            await self.db.refresh(user)
            if invite:
                await self.db.refresh(invite)
            await self.db.commit()
        else:
            await self.db.flush()
        logger.info(
            "superadmin.admin.created id=%s tenant=%s role=%s by=%s",
            user.id, tenant_id, payload.role, superadmin_id,
        )
        return user, invite

    async def _sync_user_role(
        self, user_id: uuid.UUID, tenant_id: uuid.UUID, role: str
    ) -> None:
        # Platform superadmin authentication intentionally enables only the
        # platform policy (app.is_superadmin).  user_roles keeps strict
        # tenant-only FORCE RLS, so bind the already-authorized target tenant
        # before reading or writing its role ledger.  The router validates the
        # tenant before this service method is reached; tenant creation binds
        # the same id earlier, making this call idempotent in the wizard flow.
        await self.bind_tenant_context(tenant_id)
        existing_role = (
            await self.db.execute(
                select(UserRole).where(
                    UserRole.user_id == user_id,
                    UserRole.tenant_id == tenant_id,
                )
            )
        ).scalar_one_or_none()
        if existing_role:
            existing_role.role = role
        else:
            self.db.add(UserRole(user_id=user_id, tenant_id=tenant_id, role=role))
        await self.db.flush()

    async def bind_tenant_context(self, tenant_id: uuid.UUID) -> None:
        """Bind an already-authorized target tenant for FORCE-RLS writes."""
        await self.db.execute(
            text("SELECT set_current_tenant(:tenant_id)"),
            {"tenant_id": str(tenant_id)},
        )

    async def update_admin(
        self,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
        payload: AdminUpdate,
        *,
        commit: bool = True,
    ) -> User:
        await self.bind_tenant_context(tenant_id)
        user = await self._get_user_in_tenant(tenant_id, user_id)
        changes: dict = {}
        for field in ("role", "is_active", "first_name", "last_name"):
            new_value = getattr(payload, field)
            if new_value is not None and getattr(user, field) != new_value:
                changes[field] = {"from": getattr(user, field), "to": new_value}
                setattr(user, field, new_value)
        if changes:
            if payload.role is not None:
                await self._sync_user_role(user.id, tenant_id, payload.role)
            await self.db.flush()
            await self.db.refresh(user)
            if commit:
                await self.db.commit()
            logger.info(
                "superadmin.admin.updated id=%s tenant=%s changes=%s",
                user_id, tenant_id, list(changes.keys()),
            )
        return user

    async def deactivate_admin(
        self,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
        *,
        commit: bool = True,
    ) -> None:
        """Soft-delete: set is_active=false. Reversible from the same UI."""
        await self.bind_tenant_context(tenant_id)
        user = await self._get_user_in_tenant(tenant_id, user_id)
        if user.role == "superadmin":
            raise ValueError(
                "Cannot deactivate a superadmin via this endpoint. "
                "Use direct DB access for that — it's a privilege-escalation guard."
            )
        user.is_active = False
        user.status = "inactive"
        await self.db.flush()
        if commit:
            await self.db.commit()
        logger.info(
            "superadmin.admin.deactivated id=%s tenant=%s", user_id, tenant_id
        )

    # ── Helpers ────────────────────────────────────────────────────

    async def _find_existing_user(
        self, tenant_id: uuid.UUID, payload: AdminCreate
    ) -> User | None:
        if payload.email:
            result = await self.db.execute(
                select(User).where(
                    User.tenant_id == tenant_id, User.email == payload.email
                )
            )
            return result.scalar_one_or_none()
        if payload.telegram_id:
            result = await self.db.execute(
                select(User).where(
                    User.tenant_id == tenant_id, User.telegram_id == payload.telegram_id
                )
            )
            return result.scalar_one_or_none()
        return None

    async def _get_user_in_tenant(self, tenant_id: uuid.UUID, user_id: uuid.UUID) -> User:
        user = await self.db.get(User, user_id)
        if user is None or user.tenant_id != tenant_id:
            raise LookupError(f"User {user_id} not found in tenant {tenant_id}")
        return user
