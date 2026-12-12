"""Explicit server-owned V3 pending mode; no route or credential selection."""
from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import UUID, uuid4

from app.modules.ai.direct_luna_responses_client import ResponsesRejectedError
from app.modules.ai.managed_response_rejection import ManagedResponseRejectedError
from app.modules.ai.v3.extraction_checkpoint import (
    ExtractionOutcomeUnknownError,
    ModelResponseContractError,
    StageDiagnostic,
)
from app.modules.ai.v3.native_review_recovery import SemanticBlankScope
from app.modules.ai.v3.pending_stage_transactions import (
    _locked_job,
    checked_entries,
    claim_with_pending,
    finalize_pending,
    verify_repair_slot,
    verify_source_safely,
)
from app.modules.ai.v3.rejected_artifact import ModelArtifactRejectedError
from app.modules.ai.v3.stage_checkpoint import _digest
from app.modules.ai.worker_lesson_cycle import WorkerCycleJournal

logger = logging.getLogger(__name__)


class PendingStageJournal(WorkerCycleJournal):
    def __init__(self, tenant_id: str, user_id: UUID, job_id: str, session_factory: Any, *,
                 verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]] | None = None):
        if not isinstance(user_id, UUID) or not job_id:
            raise ValueError("v3_pending_identity_invalid")
        super().__init__(tenant_id, job_id, session_factory)
        self.user_id = user_id
        self.verify_source = verify_source
        self.completed_extraction_parent_job_id: str | None = None
        self.native_generation_seconds: float | None = None
        self.native_review_replay = False
        self.explicit_stage_retries: dict[str, Any] | None = None
        self.finalize_saved_only = False

    async def run_pending(self, *, plan: dict[str, Any], result_key: str, claim_key: str,
                          validate_value: Callable[[dict[str, Any]], dict[str, Any]],
                          validate_response: Callable[[Any], dict[str, Any]],
                          invoke: Callable[[], Awaitable[Any]],
                          _owned_claim_guard: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]] | None = None,
                          _direct_metadata: Callable[[], dict[str, Any]] | None = None,
                          _completed_response: Callable[[str, Exception], ManagedResponseRejectedError | None] | None = None,
                          author_custody: Callable[[Any], dict[str, Any] | None] | None = None,
                          premise_sources: dict[str, list[str]] | None = None,
                          legacy_final_branch: bool = False,
                          operational_bank: bool = False,
                          semantic_blank_scope: SemanticBlankScope | None = None,
                          joint_editor_format: dict[str, Any] | None = None,
                          ) -> dict[str, Any]:
        from app.modules.ai.managed_luna_client import ManagedLunaHttpRejectedError
        from app.modules.ai.v3.revision_policy import SIMPLE_COURSE_REVIEW_V12_POLICY
        verify_source = self.verify_source
        if _owned_claim_guard is not None:
            if not callable(verify_source) or not callable(_owned_claim_guard):
                raise ExtractionOutcomeUnknownError("v3_pending_guard_unverified")
            base_verify = verify_source
            async def guarded(session: Any, job: Any, checked_plan: dict[str, Any]) -> bool:
                return (await base_verify(session, job, checked_plan) is True
                        and await _owned_claim_guard(session, job, checked_plan) is True)
            verify_source = guarded
        if self.native_review_replay:
            from app.modules.ai.v3.native_review_recovery import recover_review

            if not callable(verify_source):
                raise ExtractionOutcomeUnknownError("v3_native_review_replay_unverified")
            return await recover_review(
                self, plan=plan, result_key=result_key, claim_key=claim_key, validate_value=validate_value,
                validate_response=validate_response, verify_source=verify_source,
                premise_sources=premise_sources, legacy_final_branch=legacy_final_branch,
                operational_bank=operational_bank, semantic_blank_scope=semantic_blank_scope,
                joint_editor_format=joint_editor_format,
            )
        digest = _digest(plan)
        marker = {"identity": digest, "claim_token": uuid4().hex}
        restored = await claim_with_pending(journal=self, user_id=self.user_id, plan=plan, result_key=result_key,
                                            claim_key=claim_key, marker=marker, validate=validate_value,
                                            verify_source=verify_source)
        if restored is not None:
            return restored
        phase = "stage_validation"
        diagnostic_phase = "stage_claim_check"
        received: Any = None
        recovered_rejection: ModelArtifactRejectedError | None = None

        def diagnostic(error: BaseException) -> StageDiagnostic:
            stage = plan.get("stage")
            stage = stage if stage in ("lesson", "review", "repair") else "extraction"
            if isinstance(error, ModelResponseContractError):
                return StageDiagnostic(stage, diagnostic_phase, error.code, error.problem_field)
            if isinstance(error, ModelArtifactRejectedError) and error.completion_confirmed:
                code = "v3_provider_completed_response_invalid"
            elif isinstance(error, TimeoutError):
                code = "v3_stage_timeout"
            elif isinstance(error, asyncio.CancelledError):
                code = "v3_stage_cancelled"
            else:
                code = "v3_pending_provider_outcome_unknown"
            return StageDiagnostic(stage, diagnostic_phase, code)

        def held(error: BaseException) -> ExtractionOutcomeUnknownError:
            outcome = ExtractionOutcomeUnknownError("v3_pending_provider_outcome_unknown")
            outcome.diagnostic = diagnostic(error)
            return outcome

        async def retain_native(rejection: ModelArtifactRejectedError) -> None:
            from app.modules.ai.v3.managed_rejection_quarantine import retain_native_rejection
            try:
                await retain_native_rejection(journal=self, plan=plan, result_key=result_key, claim_key=claim_key,
                    marker=marker, rejection=rejection, verify_source=verify_source)
            except asyncio.CancelledError:
                raise
            except Exception:
                pass

        async def retain_completed(cause: Exception) -> None:
            if recovered_rejection is not None:
                await retain_native(recovered_rejection)
                return
            if isinstance(received, dict) and self.expected_native_profile is not None:
                identity = plan.get("identity")
                route = plan.get("route_fingerprint") or (identity.get("route_fingerprint") if isinstance(identity, dict) else None)
                request = plan.get("request_sha256") or (identity.get("prompt_sha256") if isinstance(identity, dict) else None)
                try:
                    if not isinstance(route, str) or not isinstance(request, str):
                        raise ValueError("v3_native_artifact_scope_invalid")
                    native_rejection = ModelArtifactRejectedError.from_value(received, job_id=self.job_id, route=route,
                                                                      request=request, phase=phase)
                except (ValueError, TypeError):
                    pass
                else:
                    await retain_native(native_rejection)
            if _completed_response is None:
                return
            from app.modules.ai.v3.managed_rejection_quarantine import retain_managed_rejection
            try:
                rejection = _completed_response(phase, cause)
                if rejection is not None:
                    await retain_managed_rejection(journal=self, plan=plan, result_key=result_key, claim_key=claim_key,
                        marker=marker, rejection=rejection, verify_source=verify_source)
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
        try:
            async with self.sessions() as session:
                job = await _locked_job(session, self, self.user_id)
                verify_repair_slot(job, plan, required=True)
                if verify_source is not None:
                    await verify_source_safely(verify_source, session, job, plan)
                entries = checked_entries(job.result if isinstance(job.result, dict) else {})
                if entries.get(digest) != {"claim_key": claim_key, "result_key": result_key,
                                            "token": marker["claim_token"]}:
                    raise ValueError("v3_pending_marker_mismatch")
            diagnostic_phase = "model_response"
            try:
                received = await invoke()
            except ModelArtifactRejectedError as rejection:
                if verify_source is None or (plan.get("stage") != "review" and joint_editor_format is None):
                    raise
                from app.modules.ai.v3.native_review_recovery import normalize_completed_review

                try:
                    response = validate_response(normalize_completed_review(
                        job, self.job_id, plan, rejection, premise_sources=premise_sources,
                        operational_bank=operational_bank, semantic_blank_scope=semantic_blank_scope,
                        joint_editor_format=joint_editor_format,
                    ))
                except (KeyError, TypeError, ValueError, OverflowError, RecursionError):
                    raise rejection from None
                recovered_rejection = rejection
            else:
                diagnostic_phase = "stage_validation"
                response = validate_response(received)
            phase = diagnostic_phase = "stage_metadata"
            value = {"identity": digest, "response": response, "response_sha256": _digest(response)}
            custody_value = author_custody(received) if author_custody is not None else None
            if custody_value is not None:
                value['author_custody'] = custody_value
            else:
                from app.modules.ai.v3.stage_checkpoint import ordered_response_fields
                value.update(ordered_response_fields(response))
            if _direct_metadata is not None:
                from app.modules.ai.v3.direct_usage_metadata import checked_metadata
                metadata = checked_metadata(_direct_metadata())
                value["direct_metadata"] = metadata
                value["direct_metadata_sha256"] = _digest(metadata)
            phase = diagnostic_phase = "stage_finalize"
            # Older policies require a separate delivery to resume after an unknown commit.
            readback = self.review_policy_bound and self.expected_review_policy == SIMPLE_COURSE_REVIEW_V12_POLICY
            finalized = await finalize_pending(journal=self, user_id=self.user_id, plan=plan, result_key=result_key,
                                               claim_key=claim_key, marker=marker, value=value, validate=validate_value,
                                               readback_on_commit_error=readback,
                                               verify_source=verify_source)
            if recovered_rejection is not None:
                logger.info("v3.native_review.binding_restored job_id=%s stage_sha256=%s", self.job_id, digest)
            return finalized
        except ExtractionOutcomeUnknownError as exc:
            if exc.diagnostic is None:
                exc.diagnostic = diagnostic(exc)
            await retain_completed(exc)
            raise
        except ModelArtifactRejectedError as exc:
            await retain_native(exc)
            raise held(exc) from None
        except ManagedResponseRejectedError as exc:
            from app.modules.ai.v3.managed_rejection_quarantine import retain_managed_rejection

            try:
                await retain_managed_rejection(journal=self, plan=plan, result_key=result_key, claim_key=claim_key,
                                               marker=marker, rejection=exc, verify_source=verify_source)
            except asyncio.CancelledError:
                raise
            except Exception:
                # A failed or unknown evidence write never permits acceptance or another call.
                pass
            raise held(exc) from None
        except (ResponsesRejectedError, ManagedLunaHttpRejectedError) as exc:
            from app.modules.ai.v3.pending_rejection_receipt import retain_rejection

            try:
                await retain_rejection(journal=self, plan=plan, result_key=result_key, claim_key=claim_key,
                                       marker=marker, rejection=exc, verify_source=verify_source)
            except BaseException:
                # Lost commit acknowledgment or changed ownership/source cannot authorize another call.
                pass
            raise held(exc) from exc
        except BaseException as exc:
            if isinstance(exc, Exception):
                await retain_completed(exc)
            raise held(exc) from exc
