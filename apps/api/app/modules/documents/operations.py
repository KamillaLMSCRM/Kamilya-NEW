"""Durable document indexing and maintenance operations."""

from __future__ import annotations

import hashlib
import logging
import math
import os
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast
from uuid import UUID

from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import async_session_factory
from app.core.storage import get_storage
from app.models.ai_job import AIJob
from app.models.document import Document
from app.modules.ai.ingestion import DocumentIndexingTerminalError

if TYPE_CHECKING:
    from app.modules.ai.ingestion import PreparedDocument
    from app.modules.ai.llm_client import EmbeddingBatchResult

logger = logging.getLogger(__name__)


class DocumentSourceMissingError(RuntimeError):
    """The persisted source blob no longer exists."""


class DocumentEmbeddingDeferredError(RuntimeError):
    """Keep the saved text and retry only the semantic index."""


class DocumentReindexStoppedError(RuntimeError):
    """The running delivery no longer owns the document index."""


async def _set_tenant(session, tenant_id: UUID) -> None:
    await session.execute(
        text("SELECT set_current_tenant(:tenant_id)"),
        {"tenant_id": str(tenant_id)},
    )


def apply_ingestion_result(document: Document, result: dict) -> None:
    """Apply one ingestion result to both legacy and catalog status fields."""

    chunks = int(result.get("chunks", 0))
    embeddings_written = int(result.get("embeddings_written", 0))
    embedding_unavailable = result.get("embedding_unavailable") is True
    document.index_error_code = None
    if chunks == 0:
        message = "Ingestion produced 0 chunks (file may be empty or unsupported)"
        document.embedding_status = "failed"
        document.embedding_error = message
        document.index_status = "failed"
        document.index_error_code = "no_chunks"
        document.index_message = message
    elif embeddings_written == 0 and embedding_unavailable:
        message = (
            "Source file is ready for course generation; "
            "semantic search index is temporarily unavailable."
        )
        degraded_document = cast(Any, document)
        degraded_document.embedding_status = "failed"
        degraded_document.embedding_error = message
        degraded_document.index_status = "partial"
        degraded_document.index_error_code = "embedding_providers_unavailable"
        degraded_document.index_message = message
    elif embeddings_written == 0:
        message = (
            f"All {chunks} embeddings were malformed and dropped; "
            "document is not usable for AI generation."
        )
        document.embedding_status = "failed"
        document.embedding_error = message
        document.index_status = "failed"
        document.index_error_code = "no_embeddings"
        document.index_message = message
    elif embeddings_written < chunks:
        message = (
            f"Partial: {embeddings_written}/{chunks} chunks embedded; "
            "the rest were malformed and dropped."
        )
        document.embedding_status = "success"
        document.embedding_error = message
        document.index_status = "partial"
        document.index_error_code = "partial_embeddings"
        document.index_message = message
    else:
        document.embedding_status = "success"
        document.embedding_error = None
        document.index_status = "ready"
        document.index_message = None
    document.index_chunks_total = chunks
    document.index_chunks_indexed = embeddings_written
    document.indexed_at = datetime.now(UTC)


async def _mark_reindex_failed(
    tenant_id: UUID,
    document_id: UUID,
    job_id: str,
    revision: int,
    message: str,
    error_code: str = "reindex_failed",
) -> None:
    async with async_session_factory() as session:
        await _set_tenant(session, tenant_id)
        document = await session.scalar(
            select(Document)
            .where(
                Document.id == document_id,
                Document.tenant_id == tenant_id,
            )
            .with_for_update()
        )
        job = await session.scalar(
            select(AIJob)
            .where(
                AIJob.id == job_id,
                AIJob.tenant_id == tenant_id,
            )
            .with_for_update()
        )
        if job and job.status == "cancelled":
            await session.rollback()
            return
        now = datetime.now(UTC)
        if document and document.index_revision == revision:
            document.embedding_status = "failed"
            document.embedding_error = message[:1000]
            payload = cast(dict[str, Any] | None, job.result) if job else None
            checkpoint = (payload or {}).get("source_checkpoint")
            document.index_status = "partial" if checkpoint else "failed"
            document.index_error_code = error_code
            document.index_message = (
                "Source text is ready; semantic indexing failed" if checkpoint else message[:1000]
            )
            if checkpoint is None:
                document.index_chunks_total = None
                document.index_chunks_indexed = None
        if job and job.status not in {"completed", "cancelled"}:
            job.status = "failed"
            job.stage = "failed"
            job.message = message[:1000]
            job.errors = [{"code": error_code, "message": message[:1000]}]
            job.updated_at = now
            job.completed_at = now
        await session.commit()


async def _read_prepared_document(session: AsyncSession, document: Document, job: AIJob) -> PreparedDocument | None:
    from app.modules.ai.ingestion import PreparedDocument, document_chunk_id

    checkpoint = (cast(dict[str, Any] | None, job.result) or {}).get("source_checkpoint")
    if checkpoint is None:
        return None
    tenant_id, document_id = str(document.tenant_id), str(document.id)
    if checkpoint["source_revision"] != f"document:{document.content_sha256}":
        raise ValueError("document_checkpoint_source_changed")
    rows = (
        await session.execute(
            text("""
                SELECT id, text, doc_name, headings, chunk_index
                FROM document_embeddings
                WHERE tenant_id = :tenant_id AND doc_id = :doc_id
                  AND embedding_source_revision = :source_revision
                  AND embedding_provenance_state IN ('source_text', 'verified')
                  AND embedding_index_revision_id IS NULL
                ORDER BY chunk_index
            """),
            {"tenant_id": tenant_id, "doc_id": document_id, "source_revision": checkpoint["source_revision"]},
        )
    ).all()
    if len(rows) != checkpoint["chunks"]:
        raise ValueError("document_checkpoint_chunk_count_changed")
    chunks = []
    for index, row in enumerate(rows):
        metadata = {
            "doc_id": document_id, "doc_name": row.doc_name, "headings": row.headings,
            "source_revision": checkpoint["source_revision"], "chunk_index": index,
        }
        if row.chunk_index != index or row.id != document_chunk_id(tenant_id, metadata, row.text):
            raise ValueError("document_checkpoint_chunk_changed")
        chunks.append({"text": row.text, "metadata": metadata})
    return PreparedDocument(chunks, checkpoint["conversion"], checkpoint["summary"])


async def _write_prepared_document(
    session: AsyncSession, document: Document, job: AIJob, source: PreparedDocument,
) -> None:
    from app.modules.ai.ingestion import document_chunk_id

    tenant_id, document_id = str(document.tenant_id), str(document.id)
    source_revision = f"document:{document.content_sha256}"
    if not source.chunks:
        raise ValueError("empty_document_checkpoint")
    rows = []
    for index, chunk in enumerate(source.chunks):
        content = chunk["text"]
        metadata = chunk["metadata"]
        if (metadata["doc_id"], metadata["source_revision"], metadata["chunk_index"]) != (
            document_id, source_revision, index
        ):
            raise ValueError("document_checkpoint_scope_mismatch")
        rows.append({
            "id": document_chunk_id(tenant_id, metadata, content),
            "tenant_id": tenant_id, "doc_id": document_id,
            "text": content, "headings": metadata.get("headings", ""),
            "doc_name": metadata.get("doc_name", ""),
            "source_revision": source_revision, "chunk_index": index,
            "content_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        })

    await session.execute(
        text("""
            DELETE FROM document_embeddings
            WHERE tenant_id = :tenant_id AND doc_id = :doc_id
              AND embedding_index_revision_id IS NULL
        """),
        {"tenant_id": tenant_id, "doc_id": document_id},
    )
    statement = text("""
        INSERT INTO document_embeddings (
            id, tenant_id, doc_id, text, headings, doc_name, chunk_index,
            embedding_provenance_state, embedding_source_revision, embedding_content_sha256
        ) VALUES (
            :id, :tenant_id, :doc_id, :text, :headings, :doc_name, :chunk_index,
            'source_text', :source_revision, :content_sha256
        )
    """)
    for start in range(0, len(rows), 100):
        await session.execute(statement, rows[start:start + 100])
    stored_job = cast(Any, job)
    stored_doc = cast(Any, document)
    stored_job.result = {"source_checkpoint": {
        "chunks": len(rows), "source_revision": source_revision,
        "conversion": source.conversion, "summary": source.summary,
    }}
    stored_job.stage = "embedding"
    stored_job.progress = 30
    stored_job.message = "Source text ready; semantic index is being built"
    stored_job.updated_at = datetime.now(UTC)
    stored_doc.index_status = "partial"
    stored_doc.index_error_code = "semantic_index_pending"
    stored_doc.index_message = stored_job.message
    stored_doc.index_chunks_total = len(rows)
    stored_doc.index_chunks_indexed = 0


async def run_document_reindex(
    job_id: str,
    document_id: UUID,
    tenant_id: UUID,
    revision: int,
    *,
    retry_unavailable: bool = False,
) -> dict:
    """Persist the source first and build the semantic index in the worker."""

    temp_path: str | None = None
    try:
        async with async_session_factory() as session:
            await _set_tenant(session, tenant_id)
            job = await session.scalar(
                select(AIJob)
                .where(AIJob.id == job_id, AIJob.tenant_id == tenant_id)
                .with_for_update()
            )
            document = await session.scalar(
                select(Document)
                .where(
                    Document.id == document_id,
                    Document.tenant_id == tenant_id,
                )
                .with_for_update()
            )
            if not job:
                raise RuntimeError("Document reindex job not found")
            params = cast(dict[str, Any] | None, job.params) or {}
            if (
                params.get("action") != "document_reindex"
                or params.get("document_id") != str(document_id)
                or params.get("revision") != revision
            ):
                raise DocumentReindexStoppedError("document_index_job_scope_mismatch")
            if job.status == "cancelled":
                return {"job_id": job_id, "status": "cancelled"}
            if job.status == "completed":
                return job.result or {
                    "document_id": str(document_id),
                    "revision": revision,
                    "indexed": True,
                }
            if not document:
                raise RuntimeError("Document not found")
            if document.lifecycle_status != "active":
                raise RuntimeError("Only active documents can be reindexed")
            if document.index_revision != revision:
                now = datetime.now(UTC)
                job.status = "completed"
                job.stage = "superseded"
                job.progress = 100
                job.message = "Reindex superseded by a newer revision"
                job.result = {
                    "document_id": str(document_id),
                    "revision": revision,
                    "superseded": True,
                }
                job.updated_at = now
                job.completed_at = now
                await session.commit()
                return job.result

            prepared = await _read_prepared_document(session, document, job)
            now = datetime.now(UTC)
            document.embedding_status = "pending"
            if prepared is None:
                document.index_status = "processing"
                document.index_error_code = None
                document.index_message = None
                job.stage = "download"
                job.progress = 10
                job.message = "Reading source file"
            job.status = "running"
            job.started_at = job.started_at or now
            job.updated_at = now
            storage_key = cast(str, document.s3_key)
            filename = cast(str, document.filename)
            source_revision = f"document:{document.content_sha256}"
            await session.commit()

        if prepared is None:
            blob = get_storage().get_bytes(storage_key)
            if blob is None:
                raise DocumentSourceMissingError(
                    "Source file is unavailable. Upload a new version."
                )

            suffix = Path(filename or "").suffix
            with tempfile.NamedTemporaryFile(
                prefix=f"kamilya-reindex-{document_id}-",
                suffix=suffix,
                delete=False,
            ) as temp_file:
                temp_file.write(blob)
                temp_path = temp_file.name

        from app.modules.ai.ingestion import DocumentIngestion

        ingestion = DocumentIngestion()

        async def lock_running_revision(session: AsyncSession) -> tuple[Document, AIJob]:
            await _set_tenant(session, tenant_id)
            job = await session.scalar(
                select(AIJob).where(AIJob.id == job_id, AIJob.tenant_id == tenant_id).with_for_update()
            )
            if job is None or job.status != "running":
                raise DocumentReindexStoppedError("document_index_job_not_running")
            document = await session.scalar(
                select(Document)
                .where(Document.id == document_id, Document.tenant_id == tenant_id)
                .with_for_update()
            )
            if (
                document is None or document.lifecycle_status != "active"
                or document.index_revision != revision
                or f"document:{document.content_sha256}" != source_revision
            ):
                raise DocumentReindexStoppedError("document_index_revision_superseded")
            return document, job

        async def publish_source(source: PreparedDocument) -> None:
            async with async_session_factory() as session:
                document, job = await lock_running_revision(session)
                if (cast(dict[str, Any] | None, job.result) or {}).get("source_checkpoint") is not None:
                    raise DocumentReindexStoppedError("document_source_already_prepared")
                await _write_prepared_document(session, document, job, source)
                await session.commit()
                logger.info(
                    "document.source_text.prepared document_id=%s revision=%s job_id=%s chunks=%s",
                    document_id, revision, job_id, len(source.chunks),
                )

        async def publish_vectors(chunks: list[dict[str, Any]], batch: EmbeddingBatchResult) -> int:
            async with async_session_factory() as session:
                # Hold the revision lock until the vector store's commit and exact-ID readback.
                await lock_running_revision(session)
                return await ingestion.store.add_chunks(chunks, batch, tenant_id=str(tenant_id))

        attempt_started_at = time.monotonic()

        async def report_embedding_progress(
            completed: int,
            total: int,
            provider: str,
            attempt: int,
        ) -> None:
            nonlocal attempt_started_at
            if total <= 0 or completed < 0 or completed > total:
                raise ValueError("invalid_embedding_progress")
            if completed == 0:
                attempt_started_at = time.monotonic()
            elapsed = max(0.0, time.monotonic() - attempt_started_at)
            eta_seconds = (
                math.ceil((total - completed) * elapsed / completed)
                if completed > 0 and completed < total
                else 0
            )
            progress = 30 + round(60 * completed / total)
            async with async_session_factory() as progress_session:
                await _set_tenant(progress_session, tenant_id)
                progress_job = await progress_session.scalar(
                    select(AIJob).where(AIJob.id == job_id, AIJob.tenant_id == tenant_id)
                )
                if progress_job and progress_job.status == "running":
                    params = {
                        **dict(progress_job.params or {}),
                        "progress_detail": {
                            "current": completed,
                            "total": total,
                            "estimated_remaining_seconds": eta_seconds,
                            "attempt": attempt,
                            "provider": provider,
                        },
                    }
                    await progress_session.execute(
                        update(AIJob)
                        .where(
                            AIJob.id == job_id,
                            AIJob.tenant_id == tenant_id,
                            AIJob.status == "running",
                        )
                        .values(
                            stage="embedding",
                            progress=progress,
                            message="Rebuilding document index",
                            params=params,
                            updated_at=datetime.now(UTC),
                        )
                    )
                    await progress_session.commit()

        result = await ingestion.ingest_file(
            temp_path or filename,
            doc_id=str(document_id),
            tenant_id=str(tenant_id),
            source_revision=source_revision,
            on_embedding_progress=report_embedding_progress,
            on_source_prepared=publish_source,
            store_vectors=publish_vectors,
            prepared_source=prepared,
            source_filename=filename,
        )

        async with async_session_factory() as session:
            document, job = await lock_running_revision(session)
            if retry_unavailable and result.get("embedding_unavailable") is True:
                retry_message = "Source text ready; semantic indexing will retry"
                cast(Any, job).message = retry_message
                cast(Any, document).index_message = retry_message
                await session.commit()
                raise DocumentEmbeddingDeferredError("embedding_providers_unavailable")
            apply_ingestion_result(document, result)
            now = datetime.now(UTC)
            completed_job = cast(Any, job)
            completed_job.status = "completed"
            completed_job.stage = "completed"
            completed_job.progress = 100
            completed_job.message = (
                "Document source ready without semantic index"
                if result.get("embedding_unavailable") is True
                else "Document index rebuilt"
            )
            completion = {
                "document_id": str(document_id),
                "revision": revision,
                "chunks": document.index_chunks_total,
                "embeddings_written": document.index_chunks_indexed,
                "index_status": document.index_status,
                "conversion": result.get("conversion", {}),
                "source_ready": result.get("source_ready") is True,
                "embedding_unavailable": result.get("embedding_unavailable") is True,
            }
            completed_job.result = completion
            completed_job.updated_at = now
            completed_job.completed_at = now
            await session.commit()
            return completion
    except DocumentReindexStoppedError as exc:
        return {"job_id": job_id, "status": str(exc)}
    except DocumentEmbeddingDeferredError:
        raise
    except DocumentSourceMissingError as exc:
        logger.warning(
            "Document source is missing document_id=%s revision=%s job_id=%s",
            document_id,
            revision,
            job_id,
        )
        await _mark_reindex_failed(
            tenant_id,
            document_id,
            job_id,
            revision,
            str(exc),
            error_code="source_blob_missing",
        )
        raise
    except DocumentIndexingTerminalError as exc:
        logger.warning(
            "Document content is not indexable document_id=%s revision=%s "
            "job_id=%s error_code=%s",
            document_id,
            revision,
            job_id,
            exc.error_code,
        )
        await _mark_reindex_failed(
            tenant_id,
            document_id,
            job_id,
            revision,
            str(exc),
            error_code=exc.error_code,
        )
        raise
    except Exception as exc:
        logger.exception(
            "Document reindex failed document_id=%s revision=%s job_id=%s",
            document_id,
            revision,
            job_id,
        )
        await _mark_reindex_failed(
            tenant_id,
            document_id,
            job_id,
            revision,
            str(exc),
        )
        raise
    finally:
        if temp_path:
            try:
                os.remove(temp_path)
            except OSError:
                pass


async def run_document_hash_backfill(job_id: str, tenant_id: UUID) -> dict:
    """Populate missing SHA-256 hashes from persisted source blobs."""

    async with async_session_factory() as session:
        await _set_tenant(session, tenant_id)
        job = await session.scalar(
            select(AIJob)
            .where(AIJob.id == job_id, AIJob.tenant_id == tenant_id)
            .with_for_update()
        )
        if not job:
            raise RuntimeError("Document hash backfill job not found")
        if job.status == "cancelled":
            return {"job_id": job_id, "status": "cancelled"}
        if job.status == "completed":
            return job.result or {"updated": 0, "failed": 0}
        document_ids = list(
            (
                await session.scalars(
                    select(Document.id).where(
                        Document.tenant_id == tenant_id,
                        Document.lifecycle_status == "active",
                        Document.content_sha256.is_(None),
                    )
                )
            ).all()
        )
        now = datetime.now(UTC)
        job.status = "running"
        job.stage = "hash_backfill"
        job.progress = 5
        job.message = f"Hashing {len(document_ids)} document(s)"
        job.started_at = job.started_at or now
        job.updated_at = now
        await session.commit()

    updated = 0
    failures: list[dict[str, str]] = []
    total = len(document_ids)
    for index, document_id in enumerate(document_ids, start=1):
        try:
            async with async_session_factory() as session:
                await _set_tenant(session, tenant_id)
                document = await session.scalar(
                    select(Document)
                    .where(
                        Document.id == document_id,
                        Document.tenant_id == tenant_id,
                    )
                    .with_for_update()
                )
                if not document or document.content_sha256:
                    continue
                blob = get_storage().get_bytes(document.s3_key)
                if blob is None:
                    document.embedding_status = "failed"
                    document.embedding_error = "Source file is unavailable"
                    document.index_status = "failed"
                    document.index_error_code = "source_blob_missing"
                    document.index_message = (
                        "Source file is unavailable. Upload a new version."
                    )
                    document.updated_at = datetime.now(UTC)
                    await session.commit()
                    raise RuntimeError("Source file is unavailable")
                document.content_sha256 = hashlib.sha256(blob).hexdigest()
                await session.commit()
                updated += 1
        except Exception as exc:
            logger.warning("Could not hash document_id=%s: %s", document_id, exc)
            failures.append({"document_id": str(document_id), "message": str(exc)[:500]})

        async with async_session_factory() as session:
            await _set_tenant(session, tenant_id)
            job = await session.scalar(
                select(AIJob)
                .where(AIJob.id == job_id, AIJob.tenant_id == tenant_id)
                .with_for_update()
            )
            if job:
                if job.status == "cancelled":
                    await session.rollback()
                    return {"job_id": job_id, "status": "cancelled"}
                job.progress = 5 + int(90 * index / max(total, 1))
                job.message = f"Hashed {index}/{total} document(s)"
                job.updated_at = datetime.now(UTC)
                await session.commit()

    async with async_session_factory() as session:
        await _set_tenant(session, tenant_id)
        job = await session.scalar(
            select(AIJob)
            .where(AIJob.id == job_id, AIJob.tenant_id == tenant_id)
            .with_for_update()
        )
        if not job:
            raise RuntimeError("Document hash backfill job disappeared")
        if job.status == "cancelled":
            return {"job_id": job_id, "status": "cancelled"}
        now = datetime.now(UTC)
        has_failures = bool(failures)
        job.status = "failed" if has_failures else "completed"
        job.stage = "failed" if has_failures else "completed"
        job.progress = 100
        job.message = (
            f"Document hash backfill completed with {len(failures)} failure(s)"
            if has_failures
            else "Document hash backfill completed"
        )
        job.result = {
            "scanned": total,
            "updated": updated,
            "failed": len(failures),
            "failures": failures,
        }
        job.errors = failures or None
        job.updated_at = now
        job.completed_at = now
        await session.commit()
        return job.result
