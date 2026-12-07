"""Timeline: wall-clock capture time to media time, with explicit gaps.

The reviewer must be able to jump to an event and see both tracks at that
moment. Concatenating blobs is not enough: a gap has to survive as data, not as
a silent jump. This module is pure and unit-tested; assembly and playback use it.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

# Two neighbours closer than this are the same continuous capture.
DEFAULT_TOLERANCE_MS = 2_000
# A gap shorter than this is treated as jitter, not a missing interval.
MIN_GAP_MS = 1_000


@dataclass(frozen=True)
class SegmentRecord:
    index: int
    capture_started_at: datetime
    duration_ms: int
    state: str = "stored"

    @property
    def capture_ended_at(self) -> datetime:
        return self.capture_started_at + timedelta(milliseconds=self.duration_ms)


@dataclass(frozen=True)
class Gap:
    start: datetime
    end: datetime
    reason: str
    from_index: int | None = None
    to_index: int | None = None

    @property
    def duration_ms(self) -> int:
        return max(0, int((self.end - self.start).total_seconds() * 1000))


def _as_record(item: SegmentRecord | Mapping[str, Any]) -> SegmentRecord:
    if isinstance(item, SegmentRecord):
        return item
    return SegmentRecord(
        index=int(item["index"]),
        capture_started_at=item["capture_started_at"],
        duration_ms=int(item["duration_ms"]),
        state=str(item.get("state", "stored")),
    )


def find_gaps(
    segments: Sequence[SegmentRecord | Mapping[str, Any]],
    *,
    tolerance_ms: int = DEFAULT_TOLERANCE_MS,
) -> list[Gap]:
    """Intervals the recording does not cover.

    Two causes are separated on purpose: a missing segment number means the
    fragment never arrived, a time jump means capture was interrupted. A late
    fragment closes its interval, so callers pass only stored records.
    """

    stored = sorted(
        (record for record in map(_as_record, segments) if record.state == "stored"),
        key=lambda record: record.index,
    )
    gaps: list[Gap] = []
    for previous, current in zip(stored, stored[1:], strict=False):
        expected_next = previous.index + 1
        if current.index > expected_next:
            gaps.append(
                Gap(
                    start=previous.capture_ended_at,
                    end=current.capture_started_at,
                    reason="missing_segments",
                    from_index=previous.index,
                    to_index=current.index,
                )
            )
            continue
        drift = current.capture_started_at - previous.capture_ended_at
        if drift.total_seconds() * 1000 > max(tolerance_ms, MIN_GAP_MS):
            gaps.append(
                Gap(
                    start=previous.capture_ended_at,
                    end=current.capture_started_at,
                    reason="capture_interrupted",
                    from_index=previous.index,
                    to_index=current.index,
                )
            )
    return gaps


def build_timeline(
    *,
    role: str,
    generation: int,
    segments: Sequence[SegmentRecord | Mapping[str, Any]],
    tolerance_ms: int = DEFAULT_TOLERANCE_MS,
) -> dict[str, Any]:
    """Manifest consumed by the player and by the reviewer screen."""

    records = sorted((_as_record(item) for item in segments), key=lambda record: record.index)
    gaps = find_gaps(records, tolerance_ms=tolerance_ms)
    media_cursor = 0
    entries: list[dict[str, Any]] = []
    for record in records:
        entry: dict[str, Any] = {
            "index": record.index,
            "capture_started_at": record.capture_started_at.isoformat(),
            "duration_ms": record.duration_ms,
            "state": record.state,
        }
        if record.state == "stored":
            entry["media_start_ms"] = media_cursor
            media_cursor += record.duration_ms
        else:
            entry["media_start_ms"] = None
        entries.append(entry)
    return {
        "role": role,
        "generation": int(generation),
        "media_duration_ms": media_cursor,
        "segments": entries,
        "gaps": [
            {
                "from": gap.start.isoformat(),
                "to": gap.end.isoformat(),
                "duration_ms": gap.duration_ms,
                "reason": gap.reason,
                "from_index": gap.from_index,
                "to_index": gap.to_index,
            }
            for gap in gaps
        ],
        "complete": not gaps and all(record.state == "stored" for record in records),
    }


def locate_wall_clock(
    timeline: Mapping[str, Any],
    moment: datetime,
) -> dict[str, Any]:
    """Return the media offset for a real timestamp, or the gap covering it.

    Used when a reviewer clicks an event: both tracks resolve the same moment,
    so they land on the same point or on the same gap.
    """

    for gap in timeline.get("gaps", []):
        if datetime.fromisoformat(gap["from"]) <= moment < datetime.fromisoformat(gap["to"]):
            return {"state": "gap", "gap": gap, "media_ms": None}
    best: Mapping[str, Any] | None = None
    for entry in timeline.get("segments", []):
        if entry.get("media_start_ms") is None:
            continue
        if datetime.fromisoformat(entry["capture_started_at"]) <= moment:
            best = entry
    if best is None:
        return {"state": "before_recording", "gap": None, "media_ms": None}
    start = datetime.fromisoformat(best["capture_started_at"])
    offset = int((moment - start).total_seconds() * 1000)
    if offset > best["duration_ms"]:
        return {"state": "between_segments", "gap": None, "media_ms": best["media_start_ms"] + best["duration_ms"]}
    return {"state": "media", "gap": None, "media_ms": best["media_start_ms"] + max(0, offset)}
