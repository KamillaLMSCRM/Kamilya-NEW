"""Assembly: turn acknowledged segments into one playable track plus timeline.

Whether concatenation alone is enough is decided by the M0 spike; until it is
measured, the plan says "reencode" whenever the recording is incomplete, and the
CPU profile is a result rather than an assumption.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AssemblyPlan:
    role: str
    mode: str
    segment_indexes: list[int] = field(default_factory=list)
    gaps: list[dict[str, Any]] = field(default_factory=list)
    reason: str | None = None


def plan_assembly(timeline: Mapping[str, Any]) -> AssemblyPlan:
    """Decide how to produce a playable file from a timeline."""

    segments = list(timeline.get("segments", []))
    stored = [item for item in segments if item.get("state") == "stored"]
    if not stored:
        return AssemblyPlan(
            role=str(timeline.get("role", "")),
            mode="incomplete",
            reason="no_stored_segments",
        )
    gaps = list(timeline.get("gaps", []))
    mode = "concat" if not gaps else "reencode"
    return AssemblyPlan(
        role=str(timeline.get("role", "")),
        mode=mode,
        segment_indexes=[int(item["index"]) for item in stored],
        gaps=gaps,
        reason=None if not gaps else "gaps_require_timestamp_repair",
    )


def concat_list(paths: list[str]) -> str:
    """ffmpeg concat demuxer list; quotes are escaped per ffmpeg rules."""

    lines = ["ffconcat version 1.0"]
    for path in paths:
        escaped = path.replace("'", "'\\''")
        lines.append(f"file '{escaped}'")
    return "\n".join(lines) + "\n"


def ffmpeg_concat_args(list_file: str, output_path: str) -> list[str]:
    return [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        list_file,
        "-c",
        "copy",
        "-movflags",
        "+faststart",
        output_path,
    ]
