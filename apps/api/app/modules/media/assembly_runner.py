"""Run the ffmpeg assembly for one track and store the result.

The plan (concat vs reencode) comes from the timeline. This module only does
IO: download acknowledged segments, run ffmpeg, upload the file and the
timeline next to it. Gaps stay in the timeline; they are never silently
stretched into the video.
"""

from __future__ import annotations

import hashlib
import json
import subprocess  # noqa: S404 - ffmpeg is an external binary by design
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any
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


def _download(url: str, target: Path, *, client: httpx.Client) -> str:
    """Fetch one segment and return the SHA-256 of the bytes actually stored.

    The media store has no conditional write (Garage ignores If-None-Match), so
    the only defence against a late overwrite is checking the object against the
    checksum recorded when the segment was confirmed.
    """

    digest = hashlib.sha256()
    with client.stream("GET", url) as response:
        response.raise_for_status()
        with target.open("wb") as handle:
            for chunk in response.iter_bytes():
                digest.update(chunk)
                handle.write(chunk)
    return digest.hexdigest()


def _run_ffmpeg(args: list[str], runner: Runner) -> None:
    result = runner(args, capture_output=True, check=False)
    if getattr(result, "returncode", 1) != 0:
        message = getattr(result, "stderr", b"")
        if isinstance(message, bytes):
            message = message.decode(errors="replace")
        raise RuntimeError(f"ffmpeg failed: {message[:500]}")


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

    generation = segments[0].generation if segments else 1
    timeline = build_timeline(
        role=role,
        generation=generation,
        segments=[
            SegmentRecord(
                index=row.segment_index,
                capture_started_at=row.capture_started_at,
                duration_ms=row.duration_ms,
                state=row.state,
            )
            for row in segments
        ],
    )
    plan = plan_assembly(timeline)
    if plan.mode == "incomplete":
        return {"mode": "incomplete", "assembled": False, "gaps": 0}
    # Concatenation is attempted even with gaps: the timeline already excludes
    # them from media time, so the file and the manifest agree. Reencoding is a
    # fallback only if the M0 spike shows the fragments cannot be joined.

    with tempfile.TemporaryDirectory(prefix="proctoring-") as workdir:
        work = Path(workdir)
        paths: list[str] = []
        owned_client = client is None
        http = client or httpx.Client(timeout=60.0)
        try:
            for row in sorted(segments, key=lambda item: item.segment_index):
                if row.state != "stored":
                    continue
                key = media_keys.segment_key(
                    tenant_id, session.id, role, row.generation, row.segment_index
                )
                url = storage.get_url(key, 300)
                if url is None:
                    continue
                target = work / f"{row.segment_index:06d}.webm"
                actual = _download(url, target, client=http)
                if actual != row.sha256:
                    # Never let different bytes enter the recording silently:
                    # the reviewer must see a failed assembly, not a wrong video.
                    raise RuntimeError(
                        f"segment {row.segment_index} drifted: stored {actual[:12]} "
                        f"does not match confirmed {row.sha256[:12]}"
                    )
                paths.append(str(target))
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
        "segments": len(paths),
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
        .order_by(ProctoringMediaSegment.segment_index)
    )
    return list(rows.scalars())

