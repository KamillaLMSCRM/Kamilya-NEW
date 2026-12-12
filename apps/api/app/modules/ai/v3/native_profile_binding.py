"""Bind a new ordinary V3 job to its effective provider profile before inference."""
from __future__ import annotations

from typing import Any

from app.modules.ai.v3.extraction_checkpoint import ExtractionOutcomeUnknownError
from app.modules.ai.v3.pending_stage_transactions import _locked_job
from app.modules.ai.v3.provider_profile import V3ProfiledClient
from app.modules.ai.v3.revision_policy import POLICY, read_policy

KEY = "v3_native_profile_binding"
POLICY_ID = "v3-native-profile-binding-v1"


async def bind_native_profile(*, journal: Any, user_id: Any, client: V3ProfiledClient) -> None:
    if type(client) is not V3ProfiledClient or journal.expected_revision_policy != POLICY:
        raise ValueError("v3_native_profile_scope_invalid")
    from app.modules.ai.stage_queues import BINDING
    try:
        from app.modules.ai.delivery_ownership import delivery_id
        from app.modules.ai.v3.pending_stage_transactions import has_pending
        from app.modules.ai.v3.retained_author_replay import AUTHORIZATION_KEY

        async with journal.sessions() as session:
            job = await _locked_job(session, journal, user_id)
            if read_policy(job.params.get("source_analysis")) != POLICY:
                raise ValueError("v3_native_profile_policy_changed")
            previous = (job.result or {}).get(KEY)
            if getattr(journal, "expected_review_policy", None):
                from .revision_policy import SIMPLE_COURSE_REVIEW_V12_POLICY
                if journal.expected_review_policy == SIMPLE_COURSE_REVIEW_V12_POLICY:
                    orders = client.bind_stages((job.result or {}).get(BINDING, {}), existing=previous is not None)
                    if previous is None and orders:
                        job.result = {**(job.result or {}), BINDING: orders}
            expected = {"policy": POLICY_ID, "fingerprint": client.cache_fingerprint()}
            if KEY in (job.result or {}) and previous != expected:
                raise ValueError("v3_native_profile_route_changed")
            if previous is None:
                job.result = {**(job.result or {}), KEY: expected}
            marker = job.params.get(AUTHORIZATION_KEY)
            replay = (has_pending(job.result) and isinstance(marker, dict)
                      and delivery_id.get() is not None and marker.get("delivery_id") == delivery_id.get())
            await session.commit()
        journal.expected_native_profile = expected
        journal.native_review_replay = replay
    except Exception:
        raise ExtractionOutcomeUnknownError("v3_native_profile_binding_unverified") from None
