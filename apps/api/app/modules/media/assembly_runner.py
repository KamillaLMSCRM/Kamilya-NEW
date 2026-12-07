"""Run the ffmpeg assembly for one track and store the result.

Reconstruct each MediaRecorder stream before normalizing the camera generations
to a single playable track. Upload its manifest alongside the video.
"""

from __future__ import annotations

import hashlib
import json
import subprocess  # noqa: S404 - ffmpeg is an external binary by design
import tempfile
from collections.abc import Callable
from itertools import groupby
from pathlib import Path
from typing import Any, BinaryIO
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.storage import StorageBackend
from app.modules.media import keys as media_keys
from app.modules.media.assembly import concat_list, ffmpeg_concat_args, plan_assembly
from app.modules.media.timeline import SegmentRecord, build_timeline
from app.modules.proctoring.models import ProctoringMediaSegment, ProctoringSession

Runner = Callable[..., Any]


def _download(url: str, target: BinaryIO, *, client: httpx.Client) -> str:
    """Fetch one segment and return the SHA-256 of the bytes actually stored.

    The media store has no conditional write (Garage ignores If-None-Match), so
    the only defence against a late overwrite is checking the object against the
    checksum recorded when the segment was confirmed.
    """

    digest = hashlib.sha256()
    try:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            for chunk in response.iter_bytes():
                digest.update(chunk)
                target.write(chunk)
    except httpx.HTTPError:
        raise OSError("media_segment_download_failed") from None
    return digest.hexdigest()


def _run_ffmpeg(args: list[str], runner: Runner) -> None:
    result = runner(args, capture_output=True, check=False, timeout=900)
    if getattr(result, "returncode", 1) != 0:
        message = getattr(result, "stderr", b"")
        if isinstance(message, bytes):
            message = message.decode(errors="replace")
        raise RuntimeError(f"ffmpeg failed: {message[:500]}")


def _normalize_generation(source: Path, output: Path, runner: Runner) -> None:
    # Uniform geometry and codec let us join a replacement phone to the first.
    _run_ffmpeg([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(source),
        "-map", "0:v:0", "-an", "-vf",
        "scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=15",
        "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        str(output),
    ], runner)


def assemble_track(
    *,
    storage: StorageBackend,
    tenant_id: UUID,
    session: ProctoringSession,
    segments: list[ProctoringMediaSegment],
    role: str,
    runner: Runner = subprocess.run,
    client: httpx.Client | None = None,
) -> dict[str, Any]:
    """Produce one playable file plus timeline for a track.

    Returns a summary for the task log. Raises when nothing was recorded or
    ffmpeg fails; the caller decides whether to retry.
    """

    ordered = sorted(segments, key=lambda row: (row.generation, row.segment_index))
    groups = [(generation, list(rows)) for generation, rows in groupby(ordered, key=lambda row: row.generation)]
    records: list[SegmentRecord] = []
    index_offset = 0
    for _, rows in groups:
        records.extend(SegmentRecord(
            index=index_offset + row.segment_index,
            capture_started_at=row.capture_started_at,
            duration_ms=row.duration_ms,
            state=row.state,
        ) for row in rows)
        index_offset += rows[-1].segment_index + 1
    timeline = build_timeline(role=role, generation=groups[0][0] if groups else 1, segments=records)
    plan = plan_assembly(timeline)
    if plan.mode == "incomplete":
        return {"mode": "incomplete", "assembled": False, "gaps": 0}
    with tempfile.TemporaryDirectory(prefix="proctoring-") as workdir:
        work = Path(workdir)
        paths: list[str] = []
        owned_client = client is None
        http = client or httpx.Client(timeout=60.0)
        try:
            for generation, rows in groups:
                stored = [row for row in rows if row.state == "stored"]
                if not stored:
                    continue
                # A timeslice after a missing chunk can begin inside a container
                # frame. Do not publish a file with an untrustworthy timeline.
                if any(row.segment_index != index for index, row in enumerate(stored)):
                    return {"mode": "incomplete", "assembled": False, "gaps": len(plan.gaps)}
                source = work / f"generation-{generation}.bin"
                with source.open("wb") as target:
                    for row in stored:
                        key = media_keys.segment_key(tenant_id, session.id, role, generation, row.segment_index)
                        url = storage.get_url(key, 300)
                        if url is None:
                            raise OSError("media_segment_object_missing")
                        if _download(url, target, client=http) != row.sha256:
                            raise RuntimeError(f"segment {generation}/{row.segment_index} drifted after confirmation")
                normalized = work / f"generation-{generation}.mp4"
                _normalize_generation(source, normalized, runner)
                paths.append(normalized.as_posix())
        finally:
            if owned_client:
                http.close()

        if not paths:
            raise RuntimeError("segments vanished before assembly")

        list_file = work / "segments.txt"
        list_file.write_text(concat_list(paths), encoding="utf-8")
        output = work / "assembled.mp4"
        _run_ffmpeg(ffmpeg_concat_args(str(list_file), str(output)), runner)

        storage.put_bytes(
            media_keys.assembled_key(tenant_id, session.id, role),
            output.read_bytes(),
            "video/mp4",
        )
        storage.put_bytes(
            media_keys.timeline_key(tenant_id, session.id, role),
            json.dumps(timeline, ensure_ascii=False).encode(),
            "application/json",
        )

    return {
        "mode": plan.mode,
        "assembled": True,
        "segments": len(plan.segment_indexes),
        "gaps": len(plan.gaps),
    }


async def load_segments(
    db: AsyncSession, *, tenant_id: UUID, session_id: UUID, role: str
) -> list[ProctoringMediaSegment]:
    rows = await db.execute(
        select(ProctoringMediaSegment)
        .where(
            ProctoringMediaSegment.tenant_id == tenant_id,
            ProctoringMediaSegment.session_id == session_id,
            ProctoringMediaSegment.role == role,
        )
        .order_by(ProctoringMediaSegment.generation, ProctoringMediaSegment.segment_index)
    )
    return list(rows.scalars())
