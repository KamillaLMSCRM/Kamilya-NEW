"""Document ingestion — parsing, chunking, embedding, vector store."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

from app.modules.ai.embedding_provenance import (
    VerifiedEmbeddingProvenance,
    serialize_embedding_provenance,
)
from app.modules.ai.pdf_table_layout import PDF_LAYOUT_CAPACITY_ERRORS, PDFTableLayoutError, preserve_pdf_tables
from app.modules.documents.archive_preflight import preflight_ooxml

if TYPE_CHECKING:
    from app.modules.ai.llm_client import (
        EmbeddingBatchResult,
        EmbeddingProgressCallback,
        ResilientEmbeddingsClient,
    )

logger = logging.getLogger(__name__)

MAX_XLSX_VISIBLE_SHEETS = 64
MAX_XLSX_ROWS_PER_SHEET = 200_000
MAX_XLSX_COLUMNS_PER_ROW = 512
MAX_XLSX_VISITED_CELLS = 2_000_000
MAX_XLSX_RENDERED_CHARS = 4_000_000

DOCLING_URL = os.getenv("DOCLING_URL", "")
DOCLING_API_KEY = os.getenv("DOCLING_API_KEY", "")
DOCLING_TIMEOUT_SECONDS = float(os.getenv("DOCLING_TIMEOUT_SECONDS", "900"))


class DocumentIndexingTerminalError(RuntimeError):
    """Stable non-retryable failure for unusable converted document content."""

    error_code = "document_content_unavailable"


class DocumentOCRRequiredError(DocumentIndexingTerminalError):
    """A scanned PDF has no text layer and the OCR route was unavailable."""

    error_code = "ocr_required"


class DocumentNoContentError(DocumentIndexingTerminalError):
    """Conversion completed but produced no indexable content."""

    error_code = "no_chunks"


class DocumentConverter:
    """Convert documents to markdown — remote Docling on VPS, local fallback."""

    def __init__(self, base_url: str | None = None):
        self.base_url = (base_url or DOCLING_URL).rstrip("/")

    async def convert(self, file_path: str, *, source_review_enabled: bool = False) -> dict[str, Any]:
        """Convert document to markdown + metadata."""
        filename = os.path.basename(file_path)
        ext = Path(file_path).suffix.lower()

        # Re-check Office archives at the conversion boundary as well as at
        # upload time. Existing stored documents and internal callers can
        # otherwise bypass the public upload preflight and reach Docling or a
        # local OOXML parser with a decompression bomb or unsafe member path.
        if ext in (".docx", ".xlsx"):
            with open(file_path, "rb") as source:
                preflight_ooxml(source, ext)

        # Plain text formats are already markdown-compatible. Sending them
        # through remote Docling adds minutes of latency and can make the
        # browser abort otherwise tiny uploads.
        if ext in (".txt", ".md", ".csv", ".xlsx", ".pptx"):
            return await _local_convert(file_path)

        # Try remote Docling first, but only when operators configured it.
        # A historical public-IP default made every Office/PDF upload wait for
        # a dead external service before the local fallback could run.
        try:
            if not self.base_url:
                if source_review_enabled:
                    raise RuntimeError("qa_source_review_converter_unavailable")
                return await _local_convert(file_path)
            import httpx

            with open(file_path, "rb") as f:
                expected_sha = hashlib.file_digest(f, "sha256").hexdigest() if source_review_enabled else None
                f.seek(0)
                files = {"file": (filename, f, "application/octet-stream")}
                headers = {"X-Docling-Key": DOCLING_API_KEY} if DOCLING_API_KEY else {}
                if source_review_enabled:
                    headers["X-Source-Review-Candidate"] = "qa"
                async with httpx.AsyncClient(timeout=DOCLING_TIMEOUT_SECONDS) as client:
                    resp = await client.post(
                        f"{self.base_url}/convert",
                        files=files,
                        headers=headers,
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    if source_review_enabled:
                        metadata = data.get("conversion_metadata")
                        capability = metadata.get("source_review_capability") if isinstance(metadata, dict) else None
                        if (not isinstance(capability, dict)
                                or capability.get("policy") != "qa-source-review-v1"
                                or capability.get("outcome") not in ("applied", "not_applicable_digital")
                                or capability.get("source_sha256") != expected_sha):
                            raise ValueError("qa_source_review_capability_mismatch")
                        f.seek(0)
                        if hashlib.file_digest(f, "sha256").hexdigest() != expected_sha:
                            raise ValueError("qa_source_review_input_changed")
                    recovered_tables = 0
                    if ext == ".pdf" and data.get("engine") == "markitdown":
                        data["markdown"], recovered_tables = await asyncio.to_thread(
                            preserve_pdf_tables, file_path, data["markdown"],
                        )
                    return {
                        "markdown": data["markdown"],
                        "metadata": {
                            "filename": filename,
                            "size": os.path.getsize(file_path),
                            "pages": data.get("pages", 0),
                            "tables": max(data.get("tables", 0), recovered_tables),
                            "engine": data.get("engine", "docling"),
                            "engine_version": data.get("engine_version"),
                            "fallback_used": bool(data.get("fallback_used", False)),
                            "warnings": list(data.get("warnings") or []) + (
                                ["Ruled PDF tables restored from verified source geometry."]
                                if recovered_tables else []
                            ),
                            "profile": data.get("profile"),
                            "routing_reason": data.get("routing_reason"),
                            **({key: metadata[key] for key in (
                                "review_only_source_composites", "review_only_source_unresolved"
                            ) if key in metadata} if source_review_enabled and isinstance(metadata, dict) else {}),
                        },
                    }
        except PDFTableLayoutError as exc:
            # A text-only fallback would silently discard the same table again.
            if str(exc) in PDF_LAYOUT_CAPACITY_ERRORS:
                raise DocumentIndexingTerminalError(
                    "PDF table verification exceeded the document processing capacity."
                ) from exc
            raise DocumentIndexingTerminalError(
                "PDF table relationships could not be verified from the source."
            ) from exc
        except Exception as e:
            if source_review_enabled:
                raise RuntimeError("qa_source_review_converter_unavailable") from e
            response = getattr(e, "response", None)
            status_code = getattr(response, "status_code", "unknown")
            logger.warning(
                "Remote Docling conversion failed error_type=%s status_code=%s",
                type(e).__name__,
                status_code,
            )

        # Local fallback
        return await _local_convert(file_path)


def spreadsheet_cell_text(value: object) -> str:
    if value is None:
        return ""
    rendered = value.isoformat() if isinstance(value, date | datetime) else str(value)
    return rendered.replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


async def _local_convert(file_path: str) -> dict[str, Any]:
    """Convert common source formats without an external document service."""
    ext = Path(file_path).suffix.lower()
    engine: str
    pages = 0
    tables = 0
    if ext in (".txt", ".md", ".csv"):
        content = Path(file_path).read_text(encoding="utf-8")
        engine = "plain_text"
    elif ext == ".docx":
        from docx import Document
        from docx.table import Table

        try:
            document = Document(file_path)
        except Exception as exc:
            raise RuntimeError("Document conversion is unavailable for .docx") from exc
        blocks: list[str] = []
        for block in document.iter_inner_content():
            if isinstance(block, Table):
                rows = [[cell.text.replace("\n", " ").strip() for cell in row.cells] for row in block.rows]
                if not rows:
                    continue
                width = max(len(row) for row in rows)
                normalized = [row + [""] * (width - len(row)) for row in rows]
                blocks.append("| " + " | ".join(normalized[0]) + " |")
                blocks.append("| " + " | ".join(["---"] * width) + " |")
                blocks.extend("| " + " | ".join(row) + " |" for row in normalized[1:])
                tables += 1
                continue

            text_value = block.text.strip()
            if not text_value:
                continue
            style_name = (block.style.name or "") if block.style else ""
            if style_name.lower().startswith("heading"):
                suffix = style_name.split()[-1]
                level = int(suffix) if suffix.isdigit() else 1
                blocks.append(f"{'#' * min(max(level, 1), 6)} {text_value}")
            else:
                blocks.append(text_value)
        content = "\n\n".join(blocks)
        engine = "python-docx"
    elif ext == ".xlsx":
        from openpyxl import load_workbook  # type: ignore[import-untyped]

        try:
            workbook = load_workbook(file_path, read_only=True, data_only=False)
        except Exception as exc:
            raise RuntimeError("Document conversion is unavailable for .xlsx") from exc
        blocks = []
        worksheets: list[dict[str, object]] = []
        visible_sheet_count = 0
        visited_cells = 0
        rendered_chars = 0
        try:
            for worksheet in workbook.worksheets:
                if worksheet.sheet_state != "visible":
                    continue
                visible_sheet_count += 1
                if visible_sheet_count > MAX_XLSX_VISIBLE_SHEETS:
                    raise RuntimeError("XLSX source exceeds safe conversion limits")
                sheet_rows: list[list[str]] = []
                for row_index, raw_row in enumerate(
                    worksheet.iter_rows(values_only=True),
                    start=1,
                ):
                    if row_index > MAX_XLSX_ROWS_PER_SHEET:
                        raise RuntimeError("XLSX source exceeds safe conversion limits")
                    if len(raw_row) > MAX_XLSX_COLUMNS_PER_ROW:
                        raise RuntimeError("XLSX source exceeds safe conversion limits")
                    visited_cells += len(raw_row)
                    if visited_cells > MAX_XLSX_VISITED_CELLS:
                        raise RuntimeError("XLSX source exceeds safe conversion limits")
                    row = [spreadsheet_cell_text(value) for value in raw_row]
                    while row and not row[-1]:
                        row.pop()
                    if row and any(row):
                        rendered_chars += sum(len(cell) for cell in row)
                        if rendered_chars > MAX_XLSX_RENDERED_CHARS:
                            raise RuntimeError("XLSX source exceeds safe conversion limits")
                        sheet_rows.append(row)
                if not sheet_rows:
                    continue
                width = max(len(row) for row in sheet_rows)
                normalized = [row + [""] * (width - len(row)) for row in sheet_rows]
                sheet_name = spreadsheet_cell_text(worksheet.title).replace("[", "(").replace("]", ")")
                blocks.append(f"# [Worksheet] {sheet_name}")
                blocks.append("| " + " | ".join(normalized[0]) + " |")
                blocks.append("| " + " | ".join(["---"] * width) + " |")
                blocks.extend("| " + " | ".join(row) + " |" for row in normalized[1:])
                worksheets.append(
                    {
                        "name": sheet_name,
                        "nonempty_rows": len(normalized),
                        "nonempty_cells": sum(bool(cell) for row in normalized for cell in row),
                        "columns": width,
                    }
                )
        finally:
            workbook.close()
        content = "\n\n".join(blocks)
        tables = len(worksheets)
        engine = "openpyxl"
    elif ext == ".pptx":
        from app.modules.ai.pptx_source import PresentationNeedsTextError, read_presentation

        try:
            presentation = await asyncio.to_thread(read_presentation, file_path)
        except PresentationNeedsTextError as exc:
            raise DocumentOCRRequiredError(str(exc)) from exc
        content, pages, tables = presentation.markdown, presentation.slides, presentation.tables
        engine = "native-pptx"
    elif ext == ".pdf":
        from pypdf import PdfReader

        try:
            reader = PdfReader(file_path)
        except Exception as exc:
            raise RuntimeError("Document conversion is unavailable for .pdf") from exc
        pages = len(reader.pages)
        content = "\n\n".join((page.extract_text() or "").strip() for page in reader.pages)
        engine = "pypdf"
    else:
        raise RuntimeError(f"Document conversion is unavailable for {ext or 'this file type'}")
    metadata = {
        "filename": os.path.basename(file_path),
        "size": os.path.getsize(file_path),
        "pages": pages,
        "tables": tables,
        "engine": engine,
        "engine_version": None,
        "fallback_used": ext not in (".txt", ".md", ".csv", ".xlsx", ".pptx"),
        "warnings": [],
    }
    if ext == ".xlsx":
        metadata["worksheets"] = worksheets
    return {
        "markdown": content,
        "metadata": metadata,
    }


_ORDINAL_HEADING_RE = re.compile(
    r"^#*\s*(?P<number>\d+(?:\.\d+)+(?:[.)])?|\d+[.)])\s+(?P<body>.+?)\s*$"
)
_RUSSIAN_INFINITIVE_SUFFIXES = (
    "ть",
    "ться",
    "ти",
    "ать",
    "ять",
    "ить",
    "еть",
    "уть",
    "чь",
)
_RUSSIAN_FINITE_SUFFIXES = (
    "аю",
    "яю",
    "ешь",
    "ишь",
    "ает",
    "яет",
    "аете",
    "яете",
    "ете",
    "ите",
    "ают",
    "яют",
    "уют",
    "ется",
    "ится",
    "аются",
    "яются",
)
_RUSSIAN_CONTEXTUAL_FINITE_SUFFIXES = ("ет", "ит", "ем", "им", "ют", "ут", "ят", "ат")
_ENGLISH_IMPERATIVE_ACTIONS = frozenset(
    {
        "check",
        "complete",
        "confirm",
        "document",
        "ensure",
        "follow",
        "identify",
        "inspect",
        "keep",
        "measure",
        "open",
        "place",
        "record",
        "remove",
        "review",
        "store",
        "submit",
        "use",
        "verify",
    }
)
_ENGLISH_SUBJECT_STARTS = frozenset(
    {"a", "an", "employee", "operator", "the", "user", "worker"}
)
_RUSSIAN_ACTION_PREFIXES = frozenset(
    {"в", "если", "когда", "не", "перед", "после", "при"}
)
_ORDINAL_CLAUSE_MAX_WORDS = 24
_ORDINAL_CLAUSE_MAX_CHARS = 240


@lru_cache(maxsize=1)
def _russian_morph_analyzer() -> Any:
    import pymorphy3  # type: ignore[import-untyped]

    return pymorphy3.MorphAnalyzer()


@lru_cache(maxsize=4_096)
def _is_unambiguous_finite_verb(word: str) -> bool:
    try:
        parses = _russian_morph_analyzer().parse(word)
    except (ImportError, OSError, RuntimeError, ValueError):
        return False
    return bool(parses) and all(
        parse.tag.POS == "VERB" and parse.tag.mood == "indc" for parse in parses
    )


def _starts_with_oblique_nominal_fragment(value: str) -> bool:
    match = re.match(r"[^\W\d_]+", value, re.UNICODE)
    if match is None:
        return False
    try:
        parses = _russian_morph_analyzer().parse(match.group().casefold())
    except (ImportError, OSError, RuntimeError, ValueError):
        return False
    return bool(parses) and all(
        parse.tag.POS in {"NOUN", "ADJF", "PRTF"}
        and parse.tag.case is not None
        and parse.tag.case != "nomn"
        for parse in parses
    )


def is_sentence_like_ordinal_heading(value: str) -> bool:
    """Distinguish converted action-list items from numbered section headings.

    This is deliberately a bounded heuristic, not language parsing.  Ordinal
    markers are treated as body evidence only when the text contains a narrow
    action signal; short nominal headings, including prepositional headings,
    remain structural even if they contain terminal punctuation.
    """

    match = _ORDINAL_HEADING_RE.match(value.strip())
    if match is None:
        return False
    body = " ".join(match.group("body").split())
    # Numbered nominal members of a source checklist are body evidence too.
    # Promoting "2) движимое имущество;" to a section detaches its governing
    # "Заявитель предоставляет:" and can turn the next complete rule into an
    # apparently truncated source. Explicit uppercase nominal headings remain.
    if body.endswith(";") or (match.group("number").endswith(")") and (body[:1].islower() or re.search(r"[—–]", body))):
        return True
    normalized = body.casefold().replace("ё", "е")
    words = re.findall(r"[^\W\d_]+", normalized, re.UNICODE)
    if not words:
        return False

    if words[0].endswith(("йте", "ьте", "ите", "йтесь", "ьтесь", "итесь")):
        return True
    if words[0] in _ENGLISH_IMPERATIVE_ACTIONS:
        return True
    if len(words) < 2:
        return False
    # These common plural nouns have an infinitive-looking suffix but do not
    # make a nominal heading (e.g. evacuation routes) an instruction sentence.
    if words[0] not in {"пути", "сети"} and words[0].endswith(_RUSSIAN_INFINITIVE_SUFFIXES):
        return True
    if (
        words[0] in _RUSSIAN_ACTION_PREFIXES or body.endswith((".", "!", "?", ";"))
    ) and any(
        word.endswith(_RUSSIAN_INFINITIVE_SUFFIXES) for word in words[1:5]
    ):
        return True
    if any(word.endswith(_RUSSIAN_FINITE_SUFFIXES) for word in words[:8]):
        return True
    if (
        8 < len(words) <= _ORDINAL_CLAUSE_MAX_WORDS
        and len(body) <= _ORDINAL_CLAUSE_MAX_CHARS
        and body.endswith((".", "!", "?", ";"))
        and not {"не", "ни", "нет"}.intersection(words)
        and any(word.endswith(_RUSSIAN_FINITE_SUFFIXES) for word in words[8:])
    ):
        return True
    if any(
        index > 0
        and index + 1 < len(words)
        and word.endswith(_RUSSIAN_CONTEXTUAL_FINITE_SUFFIXES)
        and _is_unambiguous_finite_verb(word)
        for index, word in enumerate(words[:8])
    ):
        return True

    if words[0] in _ENGLISH_SUBJECT_STARTS and any(
        word.endswith(("s", "ed")) for word in words[1:]
    ):
        return True
    return False


class DocumentChunker:
    """Split documents into chunks for embedding."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_markdown(self, markdown: str, doc_id: str, doc_name: str) -> list[dict[str, Any]]:
        """Split markdown into chunks with metadata."""
        worksheet_chunks = self._chunk_worksheet_tables(markdown, doc_id, doc_name)
        if worksheet_chunks is not None:
            return worksheet_chunks

        chunks: list[dict[str, Any]] = []
        paragraphs = markdown.split("\n\n")

        current_chunk = ""
        current_headings: list[str] = []
        explicit_body_heading = bool(re.search(r"(?m)^#{1,6}\s+\d+[.)]\s+", markdown))

        def emit_current() -> str:
            if current_chunk.strip():
                chunks.append(
                    {
                        "text": current_chunk.strip(),
                        "metadata": {
                            "doc_id": doc_id,
                            "doc_name": doc_name,
                            "headings": json.dumps(current_headings, ensure_ascii=False),
                        },
                    }
                )
            # Reserve room for the separator and at least one new source
            # character, so a valid overlap always makes forward progress.
            overlap_size = min(self.chunk_overlap, max(0, self.chunk_size - 3))
            return current_chunk[-overlap_size:] if overlap_size else ""

        def take_prefix(value: str, available: int) -> str:
            """Prefer a complete table row or line, but split an oversized cell."""
            if len(value) <= available:
                return value
            newline = value.rfind("\n", 0, available + 1)
            if newline > 0:
                return value[: newline + 1]
            return value[:available]

        for paragraph_index, para in enumerate(paragraphs):
            para = para.strip()
            if not para:
                continue

            # Converted PDFs can render ordinal instruction sentences as Markdown
            # headings. Keep sentence-like items in their enclosing section.
            ordinal_evidence = para
            if (
                _ORDINAL_HEADING_RE.match(para)
                and not para.endswith((".", "!", "?", ";", ":"))
                and paragraph_index + 2 < len(paragraphs)
                and paragraphs[paragraph_index + 1].strip() == "-"
            ):
                continuation = paragraphs[paragraph_index + 2].strip()
                if (
                    continuation[:1].islower()
                    and not continuation.startswith(("#", "-"))
                    and _ORDINAL_HEADING_RE.match(continuation) is None
                    and _starts_with_oblique_nominal_fragment(continuation)
                ):
                    ordinal_evidence = f"{para} - {continuation}"
            sentence_like_ordinal_heading = is_sentence_like_ordinal_heading(
                ordinal_evidence
            )
            if sentence_like_ordinal_heading:
                para = para.lstrip("#").lstrip()
            # The production PDF converter can return plain text with nominal
            # numbered headings rather than Markdown headings. Preserve those
            # section boundaries; action-list sentences remain body evidence.
            ordinal_match = _ORDINAL_HEADING_RE.match(para)
            promoted_ordinal = bool(
                not sentence_like_ordinal_heading
                and not explicit_body_heading
                and not para.startswith("#")
                and "\n" not in para
                and len(para) <= 120
                and ordinal_match
                # A colon-ended clause introduction belongs to its checklist,
                # not to the nominal nested headings recovered below.
                and not para.endswith(":")
                and (not re.search(r"\d\.\d", ordinal_match.group("number"))
                     or (not ordinal_match.group("number").endswith(".")
                         and ordinal_match.group("body")[:1].isupper()))
            )
            if promoted_ordinal:
                para = "# " + para
            if para.startswith("#") and not sentence_like_ordinal_heading:
                # A heading belongs to the content that follows it. Flush the
                # previous section before changing metadata so its final chunk
                # cannot be relabelled. All genuine heading boundaries are
                # hard source boundaries: overlap from the previous section
                # can start mid-word and invalidate the next complete rule.
                if current_chunk.strip() and (current_headings or not promoted_ordinal):
                    emit_current()
                    current_chunk = ""
                level = len(para.split(" ")[0])
                title = para.lstrip("#").strip()
                if level <= len(current_headings):
                    current_headings = current_headings[: level - 1]
                current_headings.append(title)

            pending = ("\n\n" if current_chunk else "") + para
            while pending:
                available = self.chunk_size - len(current_chunk)
                if available <= 0:
                    current_chunk = emit_current()
                    continue
                if len(pending) <= available:
                    current_chunk += pending
                    break
                prefix = take_prefix(pending, available)
                current_chunk += prefix
                pending = pending[len(prefix) :]
                current_chunk = emit_current()

        # Final chunk
        if current_chunk.strip():
            chunks.append(
                {
                    "text": current_chunk.strip(),
                    "metadata": {
                        "doc_id": doc_id,
                        "doc_name": doc_name,
                        "headings": json.dumps(current_headings, ensure_ascii=False),
                    },
                }
            )

        return chunks

    def _chunk_worksheet_tables(
        self,
        markdown: str,
        doc_id: str,
        doc_name: str,
    ) -> list[dict[str, Any]] | None:
        """Keep converter-owned XLSX rows intact and repeat their table schema.

        The local XLSX converter emits one paragraph per worksheet heading,
        table header, separator, and data row. Generic character chunking can
        split a long row inside a cell, leaving both retrieval and downstream
        table parsing without its column meaning. This narrow path recognizes
        only that controlled representation; all other Markdown continues to
        use the generic chunker above.
        """

        paragraphs = [value.strip() for value in markdown.split("\n\n") if value.strip()]
        if not paragraphs or not any(value.startswith("# [Worksheet] ") for value in paragraphs):
            return None

        def table_cells(value: str) -> list[str]:
            line = value.strip()
            if not (line.startswith("|") and line.endswith("|")):
                return []
            return [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]

        def is_separator(value: str, width: int) -> bool:
            cells = table_cells(value)
            return len(cells) == width and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)

        chunks: list[dict[str, Any]] = []

        def append_chunk(
            text: str,
            worksheet_name: str,
            *,
            table_fragment: dict[str, Any] | None = None,
        ) -> None:
            if len(text) > self.chunk_size:
                raise RuntimeError("worksheet_chunk_size_invariant_failed")
            metadata = {
                "doc_id": doc_id,
                "doc_name": doc_name,
                "headings": json.dumps([worksheet_name], ensure_ascii=False),
            }
            if table_fragment is not None:
                metadata["worksheet_table_fragment"] = table_fragment
            chunks.append({"text": text, "metadata": metadata})

        def render_table(heading: str, headers: list[str], rows: list[list[str]]) -> str:
            header = "| " + " | ".join(headers) + " |"
            separator = "| " + " | ".join("---" for _header in headers) + " |"
            body = ["| " + " | ".join(row) + " |" for row in rows]
            return f"{heading}\n\n{header}\n{separator}\n" + "\n".join(body)

        def append_pathological_column(
            *,
            worksheet_name: str,
            subject_header: str,
            subject: str,
            column_header: str,
            value: str,
        ) -> None:
            """Bound visible text while retaining one exact in-memory table record."""

            visible = f"{worksheet_name}\n{subject_header}: {subject}\n{column_header}: {value}"
            for part_index, offset in enumerate(range(0, len(visible), self.chunk_size)):
                append_chunk(
                    visible[offset : offset + self.chunk_size],
                    worksheet_name,
                    table_fragment=(
                        {
                            "headers": [subject_header, column_header],
                            "cells": [subject, value],
                        }
                        if part_index == 0
                        else None
                    ),
                )

        def append_wide_row(
            heading: str,
            worksheet_name: str,
            headers: list[str],
            cells: list[str],
        ) -> None:
            """Slice a wide row by columns while repeating its subject and schema."""

            subject_header, subject = headers[0], cells[0]
            selected_headers = [subject_header]
            selected_cells = [subject]

            def flush_selected() -> None:
                nonlocal selected_headers, selected_cells
                if len(selected_headers) > 1:
                    append_chunk(
                        render_table(heading, selected_headers, [selected_cells]),
                        worksheet_name,
                    )
                selected_headers = [subject_header]
                selected_cells = [subject]

            for column_index in range(1, len(headers)):
                column_header = headers[column_index]
                value = cells[column_index]
                candidate = render_table(
                    heading,
                    [*selected_headers, column_header],
                    [[*selected_cells, value]],
                )
                if len(candidate) <= self.chunk_size:
                    selected_headers.append(column_header)
                    selected_cells.append(value)
                    continue

                flush_selected()
                empty_fragment = render_table(
                    heading,
                    [subject_header, column_header],
                    [[subject, ""]],
                )
                available = self.chunk_size - len(empty_fragment)
                if available <= 0:
                    append_pathological_column(
                        worksheet_name=worksheet_name,
                        subject_header=subject_header,
                        subject=subject,
                        column_header=column_header,
                        value=value,
                    )
                    continue
                if not value:
                    append_chunk(empty_fragment, worksheet_name)
                    continue
                for offset in range(0, len(value), available):
                    fragment = value[offset : offset + available]
                    append_chunk(
                        render_table(
                            heading,
                            [subject_header, column_header],
                            [[subject, fragment]],
                        ),
                        worksheet_name,
                    )
            flush_selected()

        index = 0
        while index < len(paragraphs):
            heading = paragraphs[index]
            if not heading.startswith("# [Worksheet] ") or index + 2 >= len(paragraphs):
                return None
            header = paragraphs[index + 1]
            header_cells = table_cells(header)
            separator = paragraphs[index + 2]
            if len(header_cells) < 2 or not is_separator(separator, len(header_cells)):
                return None

            rows: list[tuple[str, list[str]]] = []
            index += 3
            while index < len(paragraphs) and not paragraphs[index].startswith("# [Worksheet] "):
                row = paragraphs[index]
                row_cells = table_cells(row)
                if len(row_cells) != len(header_cells):
                    return None
                rows.append((row, row_cells))
                index += 1
            if not rows:
                return None

            worksheet_name = heading.removeprefix("# ").strip()
            current_rows: list[list[str]] = []

            for _raw_row, row_cells in rows:
                candidate = render_table(heading, header_cells, [*current_rows, row_cells])
                if len(candidate) <= self.chunk_size:
                    current_rows.append(row_cells)
                    continue
                if current_rows:
                    append_chunk(
                        render_table(heading, header_cells, current_rows),
                        worksheet_name,
                    )
                    current_rows = []
                single_row = render_table(heading, header_cells, [row_cells])
                if len(single_row) <= self.chunk_size:
                    current_rows.append(row_cells)
                else:
                    append_wide_row(
                        heading,
                        worksheet_name,
                        header_cells,
                        row_cells,
                    )
            if current_rows:
                append_chunk(
                    render_table(heading, header_cells, current_rows),
                    worksheet_name,
                )

        return chunks


def document_chunk_id(tenant_id: str, metadata: dict, content: str, suffix: str = "") -> str:
    identity = (
        f"{tenant_id}|{metadata['doc_id']}|{metadata['source_revision']}|"
        f"{metadata['chunk_index']}|{content}{suffix}"
    )
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


class VectorStore:
    """Supabase pgvector-backed vector store."""

    def __init__(self, persist_dir: str = "./chroma_data"):
        self.persist_dir = persist_dir

    @staticmethod
    def _active_index_visibility_clause() -> str:
        """Expose legacy rows or the exact atomically selected index revision."""
        return (
            "((document_embeddings.embedding_index_revision_id IS NULL AND NOT EXISTS ("
            "SELECT 1 FROM embedding_active_revisions AS active_index "
            "WHERE active_index.tenant_id = document_embeddings.tenant_id "
            "AND active_index.document_id = document_embeddings.doc_id"
            ")) OR document_embeddings.embedding_index_revision_id = ("
            "SELECT active_index.active_revision_id "
            "FROM embedding_active_revisions AS active_index "
            "WHERE active_index.tenant_id = document_embeddings.tenant_id "
            "AND active_index.document_id = document_embeddings.doc_id"
            "))"
        )

    async def _set_tenant_context(self, session: Any, tenant_id: str | None) -> None:
        if tenant_id:
            from sqlalchemy import text

            await session.execute(text("SELECT set_current_tenant(:tid)"), {"tid": str(tenant_id)})

    async def add_chunks(
        self,
        chunks: list[dict[str, Any]],
        embedding_batch: Any,
        tenant_id: str | None = None,
        index_revision_id: str | None = None,
        reindex_run_id: str | None = None,
    ) -> int:
        """Add chunks with embeddings to Supabase.

        The store only accepts a validated EmbeddingBatchResult. This
        fails closed before any database write if the embedding batch
        does not match the chunk count or the configured pgvector
        schema.
        """
        from sqlalchemy import text

        from app.core.config import get_settings
        from app.core.db import async_session_factory
        from app.modules.ai.llm_client import EmbeddingBatchResult

        if not tenant_id:
            raise ValueError("tenant_id_required")
        if not isinstance(embedding_batch, EmbeddingBatchResult):
            raise TypeError("embedding_batch_required")
        if (index_revision_id is None) != (reindex_run_id is None):
            raise ValueError("embedding_reindex_binding_required")
        if index_revision_id is not None:
            import re

            if not isinstance(index_revision_id, str) or not index_revision_id.strip():
                raise ValueError("invalid_embedding_index_revision_id")
            if not isinstance(reindex_run_id, str) or not re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9._:-]{0,159}", reindex_run_id
            ):
                raise ValueError("invalid_embedding_reindex_run_id")

        expected_dimensions = get_settings().EMBEDDING_DIMENSIONS
        if len(chunks) != len(embedding_batch.vectors):
            raise ValueError("embedding_batch_chunk_count_mismatch")
        if embedding_batch.storage_dimensions != expected_dimensions:
            raise ValueError("embedding_batch_storage_dimension_mismatch")

        source_revisions: set[str] = set()
        chunk_indices: set[int] = set()
        document_ids: set[str] = set()
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            source_revision = metadata.get("source_revision")
            chunk_index = metadata.get("chunk_index")
            doc_id = metadata.get("doc_id")
            if not isinstance(source_revision, str) or not source_revision:
                raise ValueError("embedding_source_revision_required")
            if type(chunk_index) is not int or chunk_index < 0:
                raise ValueError("invalid_chunk_index")
            if not isinstance(doc_id, str) or not doc_id:
                raise ValueError("document_id_required")
            source_revisions.add(source_revision)
            chunk_indices.add(chunk_index)
            document_ids.add(doc_id)
        if len(source_revisions) != 1 or len(document_ids) != 1:
            raise ValueError("mixed_document_embedding_batch")
        if len(chunk_indices) != len(chunks):
            raise ValueError("duplicate_chunk_index")

        indexed_at = datetime.now(UTC)

        async with async_session_factory() as session:
            await self._set_tenant_context(session, tenant_id)
            inserted = 0
            last_doc_id = ""
            rows: list[dict] = []
            for chunk, vector in zip(chunks, embedding_batch.vectors, strict=True):
                meta = chunk.get("metadata", {})
                last_doc_id = meta.get("doc_id", "")
                chunk_text = chunk["text"]
                chunk_index = meta["chunk_index"]
                source_revision = meta["source_revision"]
                suffix = f"|{index_revision_id}|{reindex_run_id}" if index_revision_id is not None else ""
                chunk_id = document_chunk_id(tenant_id, meta, chunk_text, suffix)
                provenance = serialize_embedding_provenance(
                    VerifiedEmbeddingProvenance(
                        space=embedding_batch.space,
                        native_dimensions=embedding_batch.native_dimensions,
                        storage_dimensions=embedding_batch.storage_dimensions,
                        content_sha256=hashlib.sha256(chunk_text.encode("utf-8")).hexdigest(),
                        source_revision=source_revision,
                        indexed_at=indexed_at,
                    )
                )
                rows.append(
                    {
                        "id": chunk_id,
                        "tenant_id": tenant_id,
                        "doc_id": last_doc_id,
                        "text": chunk_text,
                        "headings": meta.get("headings", ""),
                        "doc_name": meta.get("doc_name", ""),
                        "embedding": str(list(vector)),
                        "chunk_index": chunk_index,
                        "embedding_index_revision_id": index_revision_id,
                        "embedding_reindex_run_id": reindex_run_id,
                        **provenance,
                    }
                )
                inserted += 1
            insert_stmt = text(
                """INSERT INTO document_embeddings (
                       id, tenant_id, doc_id, text, headings, doc_name, embedding,
                       embedding_provenance_state, embedding_provider, embedding_model,
                       embedding_revision, embedding_native_dimensions, embedding_storage_dimensions,
                       embedding_content_sha256, embedding_source_revision, embedding_indexed_at,
                       chunk_index, embedding_index_revision_id, embedding_reindex_run_id
                   )
                   VALUES (
                       :id, :tenant_id, :doc_id, :text, :headings, :doc_name, :embedding,
                       :embedding_provenance_state, :embedding_provider, :embedding_model,
                       :embedding_revision, :embedding_native_dimensions, :embedding_storage_dimensions,
                       :embedding_content_sha256, :embedding_source_revision, :embedding_indexed_at,
                       :chunk_index, :embedding_index_revision_id, :embedding_reindex_run_id
                   )
                   ON CONFLICT (id) DO UPDATE SET
                       tenant_id = EXCLUDED.tenant_id,
                       doc_id = EXCLUDED.doc_id,
                       text = EXCLUDED.text,
                       headings = EXCLUDED.headings,
                       doc_name = EXCLUDED.doc_name,
                       embedding = EXCLUDED.embedding,
                       embedding_provenance_state = EXCLUDED.embedding_provenance_state,
                       embedding_provider = EXCLUDED.embedding_provider,
                       embedding_model = EXCLUDED.embedding_model,
                       embedding_revision = EXCLUDED.embedding_revision,
                       embedding_native_dimensions = EXCLUDED.embedding_native_dimensions,
                       embedding_storage_dimensions = EXCLUDED.embedding_storage_dimensions,
                       embedding_content_sha256 = EXCLUDED.embedding_content_sha256,
                       embedding_source_revision = EXCLUDED.embedding_source_revision,
                       embedding_indexed_at = EXCLUDED.embedding_indexed_at,
                       chunk_index = EXCLUDED.chunk_index,
                       embedding_index_revision_id = EXCLUDED.embedding_index_revision_id,
                       embedding_reindex_run_id = EXCLUDED.embedding_reindex_run_id
                   WHERE document_embeddings.tenant_id = EXCLUDED.tenant_id"""
            )
            for start in range(0, len(rows), 100):
                await session.execute(insert_stmt, rows[start : start + 100])
            # IMPORTANT: explicit flush before the SELECT below. Without it,
            # SQLAlchemy's text() SELECT inside the same session may not see
            # the freshly-INSERTed rows in asyncpg — the unit-of-work
            # hasn't pushed to the connection yet, and session.execute()
            # inside the same transaction can return 0 rows even when the
            # COMMIT (called below) eventually writes them. Reproduced on
            # 2026-06-26: ingested 25 chunks, session commit reported OK,
            # post-commit SELECT in the SAME session returned 0 — because
            # the SELECT ran before the flush actually pushed to pgwire.
            #
            # NOTE: under PgBouncer transaction pooling, flush() before
            # commit() can race with the connection handoff. If we see
            # 'count_in_session=0' here despite successful INSERTs, the
            # workaround is to commit first and trust the diagnostic
            # SELECT on a fresh connection (we add one below).
            await session.flush()
            await session.commit()
            # Verify exact IDs on a fresh transaction/connection. RLS remains
            # active through the tenant context, so a cross-tenant conflict or
            # incomplete write cannot be mistaken for success.
            from app.core.db import async_session_factory as _fresh_factory

            async with _fresh_factory() as fresh:
                await self._set_tenant_context(fresh, tenant_id)
                verification_sql = (
                    "SELECT COUNT(*) FROM document_embeddings "
                    "WHERE id = ANY(CAST(:ids AS text[])) "
                    "AND tenant_id = CAST(:tenant_id AS uuid) "
                    "AND doc_id = CAST(:doc_id AS text) "
                    "AND embedding_source_revision = :source_revision "
                    "AND embedding_provenance_state = 'verified'"
                )
                verification_params: dict[str, Any] = {
                    "ids": [row["id"] for row in rows],
                    "tenant_id": tenant_id,
                    "doc_id": last_doc_id,
                    "source_revision": next(iter(source_revisions)),
                }
                if index_revision_id is not None:
                    verification_sql += (
                        " AND embedding_index_revision_id = :index_revision_id"
                        " AND embedding_reindex_run_id = :reindex_run_id"
                    )
                    verification_params.update(
                        {
                            "index_revision_id": index_revision_id,
                            "reindex_run_id": reindex_run_id,
                        }
                    )
                cnt2 = await fresh.execute(
                    text(verification_sql),
                    verification_params,
                )
                count_in_fresh = cnt2.scalar()
            if count_in_fresh != len(rows):
                logger.error(
                    "add_chunks verification failed: expected=%d verified=%d",
                    len(rows),
                    count_in_fresh,
                )
                raise RuntimeError("embedding_write_verification_failed")
            print(
                f"[INGEST] add_chunks post-commit: inserted_attempted={inserted} "
                f"dropped=0 verified_in_fresh={count_in_fresh}",
                flush=True,
            )

            return 0

    async def query(
        self,
        query_embedding_batch,
        n_results: int = 10,
        where: dict | None = None,
        include: list[str] | None = None,
        tenant_id: str | None = None,
    ) -> dict:
        """Query only embeddings from the exact verified semantic space."""
        from sqlalchemy import text

        from app.core.config import get_settings
        from app.core.db import async_session_factory
        from app.modules.ai.llm_client import EmbeddingBatchResult

        if not tenant_id:
            raise ValueError("tenant_id_required")
        if not isinstance(query_embedding_batch, EmbeddingBatchResult):
            raise TypeError("embedding_batch_required")
        if len(query_embedding_batch.vectors) != 1:
            raise ValueError("single_query_embedding_required")
        if query_embedding_batch.storage_dimensions != get_settings().EMBEDDING_DIMENSIONS:
            raise ValueError("embedding_batch_storage_dimension_mismatch")

        emb = query_embedding_batch.vectors[0]

        clauses = [
            "embedding_provenance_state = 'verified'",
            self._active_index_visibility_clause(),
            "embedding_source_revision = 'document:' || ("
            "SELECT active_document.content_sha256 FROM documents AS active_document "
            "WHERE active_document.id::text = document_embeddings.doc_id "
            "AND active_document.tenant_id = document_embeddings.tenant_id"
            ")",
            "embedding_provider = :embedding_provider",
            "embedding_model = :embedding_model",
            "embedding_revision = :embedding_revision",
            "embedding_native_dimensions = :embedding_native_dimensions",
            "embedding_storage_dimensions = :embedding_storage_dimensions",
        ]
        params: dict = {
            "n": n_results,
            "embedding_provider": query_embedding_batch.space.provider,
            "embedding_model": query_embedding_batch.space.model,
            "embedding_revision": query_embedding_batch.space.revision,
            "embedding_native_dimensions": query_embedding_batch.native_dimensions,
            "embedding_storage_dimensions": query_embedding_batch.storage_dimensions,
        }
        if where:
            doc_id = where.get("doc_id")
            if doc_id:
                if isinstance(doc_id, dict) and "$in" in doc_id:
                    ids = doc_id["$in"]
                    if not ids:
                        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
                    placeholders = ", ".join(f":doc_id_{i}" for i in range(len(ids)))
                    clauses.append(f"doc_id IN ({placeholders})")
                    for i, did in enumerate(ids):
                        params[f"doc_id_{i}"] = did
                else:
                    clauses.append("doc_id = :doc_id")
                    params["doc_id"] = doc_id

        # pgvector accepts bracketed vector input. Embedding providers and
        # synthetic gates may return either lists or tuples, so normalize both.
        emb_str = str(list(emb))
        # NOTE: Use CAST(:emb AS vector) instead of ':emb'::vector or :emb::vector.
        # - ':emb'::vector (f-string interpolation) works but looks like SQL injection
        #   to security scanners, and a previous audit (a1ea9c9) flagged it.
        # - :emb::vector (bind param with cast) raises "syntax error at or near ':'"
        #   because PostgreSQL parses :emb: as a placeholder + 'vector' as literal.
        # CAST(:emb AS vector) is the standard SQL form that works with bind params
        # and is also safe-looking for auditors. emb_str is a list of floats from
        # the embedding model, not user input, so the bind value is well-typed.
        sql = text(f"""
            SELECT id, text, doc_id, tenant_id, doc_name, headings,
                   embedding_provider, embedding_model, embedding_revision,
                   embedding_native_dimensions, embedding_storage_dimensions,
                   embedding_content_sha256, embedding_source_revision,
                   embedding_indexed_at, chunk_index,
                   embedding <=> CAST(:emb AS vector) as distance
            FROM document_embeddings
            WHERE {' AND '.join(clauses)}
            ORDER BY distance ASC
            LIMIT :n
        """)
        params["emb"] = emb_str

        async with async_session_factory() as session:
            await self._set_tenant_context(session, tenant_id)
            result = await session.execute(sql, params)
            rows = result.fetchall()

        documents = [[row[1] for row in rows]]
        metadatas = [
            [
                {
                    "chunk_id": str(row[0]),
                    "doc_id": str(row[2]),
                    "tenant_id": str(row[3]),
                    "doc_name": row[4],
                    "headings": row[5],
                    "embedding_provider": row[6],
                    "embedding_model": row[7],
                    "embedding_revision": row[8],
                    "embedding_native_dimensions": row[9],
                    "embedding_storage_dimensions": row[10],
                    "embedding_content_sha256": row[11],
                    "embedding_source_revision": row[12],
                    "embedding_indexed_at": (row[13].isoformat() if hasattr(row[13], "isoformat") else str(row[13])),
                    "chunk_index": row[14],
                }
                for row in rows
            ]
        ]
        distances = [[row[15] for row in rows]]

        return {"documents": documents, "metadatas": metadatas, "distances": distances}

    async def search_full_text(
        self,
        *,
        query_text: str,
        tenant_id: str | None,
        doc_ids: list[str],
        limit: int = 30,
    ) -> list[tuple[str, dict]]:
        """Return a bounded PostgreSQL FTS candidate set inside one tenant scope."""
        from sqlalchemy import text

        from app.core.db import async_session_factory

        if not tenant_id:
            raise ValueError("tenant_id_required")
        if not isinstance(query_text, str) or not query_text.strip():
            raise ValueError("full_text_query_required")
        if (
            not isinstance(doc_ids, list)
            or not doc_ids
            or any(not isinstance(doc_id, str) or not doc_id for doc_id in doc_ids)
        ):
            raise ValueError("document_ids_required")
        if type(limit) is not int or limit < 1 or limit > 100:
            raise ValueError("invalid_full_text_limit")

        unique_doc_ids = list(dict.fromkeys(doc_ids))
        params: dict = {
            "query_text": query_text.strip(),
            "tenant_id": tenant_id,
            "limit": limit,
        }
        placeholders = ", ".join(f":doc_id_{index}" for index in range(len(unique_doc_ids)))
        for index, doc_id in enumerate(unique_doc_ids):
            params[f"doc_id_{index}"] = doc_id

        statement = text(
            f"""
            WITH query AS (
                SELECT
                    websearch_to_tsquery('russian'::regconfig, :query_text) ||
                    websearch_to_tsquery('simple'::regconfig, :query_text) AS value
            )
            SELECT id, text, doc_id, tenant_id, doc_name, headings,
                   embedding_provider, embedding_model, embedding_revision,
                   embedding_native_dimensions, embedding_storage_dimensions,
                   embedding_content_sha256, embedding_source_revision,
                   embedding_indexed_at, chunk_index,
                   ts_rank_cd(embedding_fts, query.value) AS lexical_score
            FROM document_embeddings
            CROSS JOIN query
            WHERE tenant_id = CAST(:tenant_id AS uuid)
              AND (
                  embedding_provenance_state = 'source_text'
                  OR (embedding_provenance_state = 'verified' AND {self._active_index_visibility_clause()})
              )
              AND embedding_source_revision = 'document:' || (
                  SELECT active_document.content_sha256
                  FROM documents AS active_document
                  WHERE active_document.id::text = document_embeddings.doc_id
                    AND active_document.tenant_id = document_embeddings.tenant_id
                    AND active_document.lifecycle_status = 'active'
              )
              AND doc_id IN ({placeholders})
              AND embedding_fts @@ query.value
            ORDER BY lexical_score DESC, doc_id ASC, chunk_index ASC, id ASC
            LIMIT :limit
            """
        )
        async with async_session_factory() as session:
            await self._set_tenant_context(session, tenant_id)
            result = await session.execute(statement, params)
            rows = result.fetchall()

        return [
            (
                row[1],
                {
                    "chunk_id": str(row[0]),
                    "doc_id": str(row[2]),
                    "tenant_id": str(row[3]),
                    "doc_name": row[4],
                    "headings": row[5],
                    "embedding_provider": row[6],
                    "embedding_model": row[7],
                    "embedding_revision": row[8],
                    "embedding_native_dimensions": row[9],
                    "embedding_storage_dimensions": row[10],
                    "embedding_content_sha256": row[11],
                    "embedding_source_revision": row[12],
                    "embedding_indexed_at": (row[13].isoformat() if hasattr(row[13], "isoformat") else str(row[13])),
                    "chunk_index": row[14],
                    "postgres_fts_score": float(row[15]),
                },
            )
            for row in rows
        ]

    async def get_all_chunks(
        self,
        doc_ids: list[str] | None = None,
        tenant_id: str | None = None,
    ) -> list[tuple[str, dict]]:
        """Get all chunks, optionally filtered by doc_ids."""
        from sqlalchemy import text

        from app.core.db import async_session_factory

        if not tenant_id:
            raise ValueError("tenant_id_required")
        params: dict = {}
        clauses = [
            "embedding_provenance_state = 'verified'",
            self._active_index_visibility_clause(),
            "embedding_source_revision = 'document:' || ("
            "SELECT active_document.content_sha256 FROM documents AS active_document "
            "WHERE active_document.id::text = document_embeddings.doc_id "
            "AND active_document.tenant_id = document_embeddings.tenant_id"
            ")",
        ]
        if doc_ids:
            if len(doc_ids) == 1:
                clauses.append("doc_id = :doc_id")
                params["doc_id"] = doc_ids[0]
            else:
                placeholders = ", ".join(f":doc_id_{i}" for i in range(len(doc_ids)))
                clauses.append(f"doc_id IN ({placeholders})")
                for i, did in enumerate(doc_ids):
                    params[f"doc_id_{i}"] = did
        where = "WHERE " + " AND ".join(clauses)

        async with async_session_factory() as session:
            await self._set_tenant_context(session, tenant_id)
            result = await session.execute(
                text(
                    f"SELECT id, text, doc_id, tenant_id, doc_name, headings, "
                    f"embedding_provider, embedding_model, embedding_revision, "
                    f"embedding_native_dimensions, embedding_storage_dimensions, "
                    f"embedding_content_sha256, embedding_source_revision, "
                    f"embedding_indexed_at, chunk_index "
                    f"FROM document_embeddings {where}"
                ),
                params,
            )
            rows = result.fetchall()

        return [
            (
                row[1],
                {
                    "chunk_id": str(row[0]),
                    "doc_id": str(row[2]),
                    "tenant_id": str(row[3]),
                    "doc_name": row[4],
                    "headings": row[5],
                    "embedding_provider": row[6],
                    "embedding_model": row[7],
                    "embedding_revision": row[8],
                    "embedding_native_dimensions": row[9],
                    "embedding_storage_dimensions": row[10],
                    "embedding_content_sha256": row[11],
                    "embedding_source_revision": row[12],
                    "embedding_indexed_at": (row[13].isoformat() if hasattr(row[13], "isoformat") else str(row[13])),
                    "chunk_index": row[14],
                },
            )
            for row in rows
        ]

    async def get_context_window(
        self,
        *,
        doc_id: str,
        source_revision: str,
        chunk_index: int,
        radius: int = 1,
        tenant_id: str | None = None,
    ) -> list[tuple[str, dict]]:
        """Read one bounded, version-scoped neighboring chunk window."""
        from sqlalchemy import text

        from app.core.db import async_session_factory

        if not tenant_id:
            raise ValueError("tenant_id_required")
        if not isinstance(doc_id, str) or not doc_id:
            raise ValueError("document_id_required")
        digest = source_revision.removeprefix("document:") if isinstance(source_revision, str) else ""
        if (
            not isinstance(source_revision, str)
            or not source_revision.startswith("document:")
            or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
        ):
            raise ValueError("invalid_document_source_revision")
        if type(chunk_index) is not int or chunk_index < 0:
            raise ValueError("invalid_chunk_index")
        if type(radius) is not int or radius < 0 or radius > 3:
            raise ValueError("invalid_context_radius")

        sql = text(
            f"""
            SELECT id, text, doc_id, tenant_id, doc_name, headings,
                   embedding_provider, embedding_model, embedding_revision,
                   embedding_native_dimensions, embedding_storage_dimensions,
                   embedding_content_sha256, embedding_source_revision,
                   embedding_indexed_at, chunk_index
            FROM document_embeddings
            WHERE tenant_id = CAST(:tenant_id AS uuid)
              AND (
                  embedding_provenance_state = 'source_text'
                  OR (embedding_provenance_state = 'verified' AND {self._active_index_visibility_clause()})
              )
              AND EXISTS (
                  SELECT 1 FROM documents AS d
                  WHERE d.id::text = document_embeddings.doc_id
                    AND d.tenant_id = document_embeddings.tenant_id
                    AND d.lifecycle_status = 'active'
                    AND 'document:' || d.content_sha256 = :source_revision
              )
              AND doc_id = :doc_id
              AND embedding_source_revision = :source_revision
              AND chunk_index BETWEEN :lower_index AND :upper_index
            ORDER BY chunk_index ASC, id ASC
            """
        )
        params = {
            "doc_id": doc_id,
            "source_revision": source_revision,
            "tenant_id": tenant_id,
            "lower_index": max(0, chunk_index - radius),
            "upper_index": chunk_index + radius,
        }
        async with async_session_factory() as session:
            await self._set_tenant_context(session, tenant_id)
            result = await session.execute(sql, params)
            rows = result.fetchall()

        return [
            (
                row[1],
                {
                    "chunk_id": str(row[0]),
                    "doc_id": str(row[2]),
                    "tenant_id": str(row[3]),
                    "doc_name": row[4],
                    "headings": row[5],
                    "embedding_provider": row[6],
                    "embedding_model": row[7],
                    "embedding_revision": row[8],
                    "embedding_native_dimensions": row[9],
                    "embedding_storage_dimensions": row[10],
                    "embedding_content_sha256": row[11],
                    "embedding_source_revision": row[12],
                    "embedding_indexed_at": (row[13].isoformat() if hasattr(row[13], "isoformat") else str(row[13])),
                    "chunk_index": row[14],
                },
            )
            for row in rows
        ]


class Summarizer:
    """Generate educational summaries for documents."""

    def __init__(self, llm_client=None):
        self.llm = llm_client

    async def summarize(self, markdown: str, doc_id: str, doc_name: str) -> dict:
        """Generate educational profile for a document."""
        # TODO: Call Qwen 3.5 when available
        # For now, return basic summary
        word_count = len(markdown.split())
        lines = markdown.split("\n")
        headings = [line.lstrip("#").strip() for line in lines if line.startswith("#")]

        return {
            "doc_id": doc_id,
            "doc_name": doc_name,
            "summary": f"Document with {word_count} words",
            "word_count": word_count,
            "toc": "\n".join(f"- {h}" for h in headings[:20]),
            "chapters": {},
            "educational_summary": {
                "target_audience": "General audience",
                "global_description": f"Document about {headings[0] if headings else 'various topics'}",
                "core_topics": headings[:5],
                "extractable_skills": [],
            },
        }


class EmbeddingsProvider:
    """Embeddings with automatic fallback chain.

    The configured managed-provider chain is resolved by
    ResilientEmbeddingsClient for the trusted tenant.
    Used by retrieval (Architect, Writer) and by DocumentIngestion.
    If both providers fail, indexing fails explicitly. Synthetic vectors are
    not valid for semantic retrieval or document compatibility decisions.
    """

    def __init__(
        self,
        qwen_url: str | None = None,
        *,
        tenant_id: object | None = None,
    ):
        # Keep the argument as a no-op compatibility shim for older callers.
        # Provider URLs and keys are resolved only by the tenant-aware client.
        _ = qwen_url
        self.tenant_id = tenant_id
        # Built lazily on first embed() call so config changes are picked up
        # and we don't spin up an httpx client until needed.
        self._client: ResilientEmbeddingsClient | None = None

    async def _get_client(self) -> ResilientEmbeddingsClient:
        if self._client is None:
            from app.modules.ai.llm_client import ResilientEmbeddingsClient

            self._client = await ResilientEmbeddingsClient.from_settings_async(
                tenant_id=self.tenant_id,
            )
        return self._client

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Get embeddings through managed Voyage with private fallbacks."""
        from app.modules.ai.llm_client import AllProvidersFailedError

        try:
            client = await self._get_client()
            return await client.embed_documents(texts)
        except AllProvidersFailedError:
            logger.error(
                "[EMBED_FAILOVER] All cloud embedding providers failed; " "document cannot be indexed semantically"
            )
            raise

    async def embed_documents_with_provenance(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProgressCallback | None = None,
    ) -> EmbeddingBatchResult:
        """Embed documents and retain the exact provider selected by failover."""
        from app.modules.ai.llm_client import AllProvidersFailedError

        try:
            client = await self._get_client()
            if on_progress is None:
                return await client.embed_documents_with_provenance(texts)
            return await client.embed_documents_with_provenance(
                texts,
                on_progress=on_progress,
            )
        except AllProvidersFailedError:
            logger.error(
                "[EMBED_FAILOVER] All cloud embedding providers failed; " "document cannot be indexed semantically"
            )
            raise

    async def embed_query(self, text: str) -> list[float]:
        """Embed a single query."""
        from app.modules.ai.llm_client import AllProvidersFailedError

        try:
            client = await self._get_client()
            return await client.embed_query(text)
        except AllProvidersFailedError:
            logger.error("[EMBED_FAILOVER] All cloud embedding providers failed; " "semantic query cannot be executed")
            raise

    async def embed_query_with_provenance(self, text: str) -> EmbeddingBatchResult:
        """Embed one semantic query and retain the selected embedding space."""
        from app.modules.ai.llm_client import AllProvidersFailedError

        try:
            client = await self._get_client()
            return await client.embed_query_with_provenance(text)
        except AllProvidersFailedError:
            logger.error("[EMBED_FAILOVER] All cloud embedding providers failed; " "semantic query cannot be executed")
            raise


@dataclass(frozen=True)
class PreparedDocument:
    chunks: list[dict[str, Any]]
    conversion: dict[str, Any]
    summary: dict[str, Any]


class DocumentIngestion:
    """Full ingestion pipeline: parse → chunk → embed → store → summarize."""

    def __init__(
        self,
        persist_dir: str = "./chroma_data",
        summaries_dir: str = "./summaries",
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        qwen_embeddings_url: str | None = None,
    ):
        self.persist_dir = persist_dir
        self.summaries_dir = summaries_dir
        self._qwen_embeddings_url = qwen_embeddings_url
        self.converter = DocumentConverter()
        self.chunker = DocumentChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.store = VectorStore(persist_dir)
        self.summarizer = Summarizer()
        self.embeddings = EmbeddingsProvider(qwen_url=qwen_embeddings_url)

    async def ingest_file(
        self,
        file_path: str,
        doc_id: str | None = None,
        tenant_id: str | None = None,
        *,
        source_revision: str | None = None,
        on_embedding_progress: EmbeddingProgressCallback | None = None,
        on_source_prepared: Callable[[PreparedDocument], Awaitable[None]] | None = None,
        store_vectors: Callable[[list[dict[str, Any]], EmbeddingBatchResult], Awaitable[int]] | None = None,
        prepared_source: PreparedDocument | None = None,
        source_filename: str | None = None,
    ) -> dict:
        """Convert and embed, or continue embedding an existing text checkpoint."""
        if not tenant_id:
            raise ValueError("tenant_id_required")
        filename = source_filename or os.path.basename(file_path)
        if not doc_id:
            doc_id = hashlib.md5(filename.encode()).hexdigest()[:12]

        print(f"[INGEST] start doc_id={doc_id}", flush=True)

        markdown = ""
        if prepared_source is None:
            # Step 1: Convert to markdown
            converted = await self.converter.convert(file_path)
            markdown = converted["markdown"]
            conversion_metadata = dict(converted.get("metadata") or {})
            print(
                f"[INGEST] converted {len(markdown)} chars "
                f"engine={conversion_metadata.get('engine', 'unknown')} "
                f"fallback={conversion_metadata.get('fallback_used', False)}",
                flush=True,
            )

            # Step 2: Chunk
            chunks = self.chunker.chunk_markdown(markdown, doc_id, filename)
            if source_revision is None:
                source_revision = f"document:{hashlib.sha256(markdown.encode('utf-8')).hexdigest()}"
            else:
                prefix, separator, digest = source_revision.partition(":")
                if (
                    prefix != "document"
                    or separator != ":"
                    or len(digest) != 64
                    or any(character not in "0123456789abcdef" for character in digest)
                ):
                    raise ValueError("invalid_document_source_revision")
            for chunk_index, chunk in enumerate(chunks):
                metadata = chunk.setdefault("metadata", {})
                metadata["source_revision"] = source_revision
                metadata["chunk_index"] = chunk_index
            print(f"[INGEST] chunked {len(chunks)} chunks", flush=True)

            if not chunks:
                conversion_engine = str(conversion_metadata.get("engine") or "")
                if Path(file_path).suffix.lower() == ".pdf" and conversion_engine == "pypdf":
                    raise DocumentOCRRequiredError(
                        "This scanned PDF has no text layer and requires OCR. "
                        "The OCR service is currently unavailable; retry after it is restored."
                    )
                raise DocumentNoContentError(
                    "Document conversion produced no indexable text. " "Upload a document containing readable text."
                )

            if on_source_prepared is not None:
                summary = await self.summarizer.summarize(markdown, doc_id, filename)
                prepared_source = PreparedDocument(chunks, conversion_metadata, summary)
                await on_source_prepared(prepared_source)
        else:
            chunks = prepared_source.chunks
            conversion_metadata = prepared_source.conversion
            if not chunks or any(
                chunk["metadata"]["doc_id"] != doc_id
                or chunk["metadata"]["source_revision"] != source_revision
                for chunk in chunks
            ):
                raise ValueError("prepared_document_scope_mismatch")

        # Step 3: Embed (Voyage V4 → Qwen replicas → Cohere). A readable original is the
        # source of truth for course generation, so total provider exhaustion
        # degrades semantic search but must not make the source unusable.
        texts = [c["text"] for c in chunks]
        embedding_provider = self.embeddings
        if isinstance(embedding_provider, EmbeddingsProvider):
            # Bind the provider to this invocation's trusted document tenant.
            # A reusable ingestion object must never retain another tenant's
            # resolved client or provider key.
            embedding_provider = EmbeddingsProvider(
                qwen_url=self._qwen_embeddings_url,
                tenant_id=tenant_id,
            )
        try:
            if on_embedding_progress is None:
                embedding_batch = await embedding_provider.embed_documents_with_provenance(texts)
            else:
                embedding_batch = await embedding_provider.embed_documents_with_provenance(
                    texts,
                    on_progress=on_embedding_progress,
                )
            embeddings = embedding_batch.as_lists()
            print(
                f"[INGEST] embedded {len(embeddings)} vectors " f"(dim={len(embeddings[0]) if embeddings else 0})",
                flush=True,
            )
        except Exception as e:
            from app.modules.ai.llm_client import AllProvidersFailedError

            if isinstance(e, AllProvidersFailedError):
                logger.warning(
                    "[EMBED_DEGRADED] Semantic indexing providers are unavailable; "
                    "the verified original source remains ready for direct-source generation"
                )
                return {
                    "doc_id": doc_id,
                    "filename": filename,
                    "chunks": len(chunks),
                    "summary": None,
                    "embeddings_written": 0,
                    "conversion": conversion_metadata,
                    "source_ready": True,
                    "embedding_unavailable": True,
                }
            # If the embedding chain blew up (not just failed-over), surface
            # it loudly. Status will be set to 'failed' by the caller.
            print(f"[INGEST] EMBED RAISED: {type(e).__name__}: {e}", flush=True)
            raise

        # Step 4: Store in pgvector
        try:
            if store_vectors is None:
                dropped = await self.store.add_chunks(chunks, embedding_batch, tenant_id=tenant_id)
            else:
                dropped = await store_vectors(chunks, embedding_batch)
            print(
                f"[INGEST] stored (dropped={dropped})",
                flush=True,
            )
            embeddings_written = len(chunks) - dropped
            if embeddings_written == 0 and len(chunks) > 0:
                # Every chunk's embedding was malformed. Surface this so
                # the upload router can mark embedding_status='failed'
                # instead of pretending the doc is good to use.
                raise RuntimeError(
                    f"All {len(chunks)} embeddings were malformed "
                    f"(None/NaN/inf/wrong dimensions). "
                    f"Doc will not be usable for AI generation."
                )
        except Exception as e:
            print(f"[INGEST] STORE RAISED: {type(e).__name__}: {e}", flush=True)
            raise

        # Step 5: Generate summary
        summary = (
            prepared_source.summary
            if prepared_source is not None
            else await self.summarizer.summarize(markdown, doc_id, filename)
        )
        os.makedirs(self.summaries_dir, exist_ok=True)
        summary_path = os.path.join(self.summaries_dir, f"{doc_id}.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print("[INGEST] summary saved", flush=True)

        return {
            "doc_id": doc_id,
            "filename": filename,
            "chunks": len(chunks),
            "summary": summary,
            "embeddings_written": embeddings_written,
            "conversion": conversion_metadata,
            "source_ready": True,
        }

    async def ingest_files(
        self,
        file_paths: list[str],
        *,
        tenant_id: str,
    ) -> list[dict]:
        """Ingest multiple files."""
        results = []
        for fp in file_paths:
            result = await self.ingest_file(fp, tenant_id=tenant_id)
            results.append(result)
        return results
