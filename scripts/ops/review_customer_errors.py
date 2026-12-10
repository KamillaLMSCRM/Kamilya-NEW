#!/usr/bin/env python3
"""Summarize production operation events without exporting raw logs."""

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

PRODUCTION_CONTAINER = re.compile(
    r"kamilya-(?:blue|green|runtime)-(?:api|worker-(?:ai|documents|ops)(?:-replica)?)-1\Z"
)
ROUTE = re.compile(r"(?:/[A-Za-z0-9_{}./-]{1,220}|unmatched)\Z")
LABEL = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,95}\Z")
IDENTIFIER = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")
RELEASE = re.compile(r"[0-9a-f]{40}\Z")
FIELD_PATH = re.compile(r"(?:/(?:[a-z][a-z0-9_]{0,47}|[0-9]{1,6})){1,12}\Z")
CELERY_PREFIX = re.compile(r"^\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3}: "
                          r"(?:DEBUG|INFO|WARNING|ERROR|CRITICAL)/[A-Za-z0-9_-]+\]\s+")
TERMINAL = {
    "worker.task.finished": ("outcome", {"failure", "revoked", "rejected", "retry"}),
    "generation.state.saved": ("status", {"failed"}),
    "generation.reconciliation.held": ("", set()),
    "generation.reconciliation.hold_failed": ("", set()),
    "source_review.analysis.failed": ("", set()),
    "source_review.finished": ("outcome", {"failed", "interrupted"}),
}


def parse_event(line: str) -> dict | None:
    timestamp, sep, payload = line.partition(" ")
    if not sep:
        return None
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,9})?Z", timestamp):
        return None
    if payload.startswith("{"):
        try:
            row = json.loads(payload)
        except json.JSONDecodeError:
            return None
        if not isinstance(row, dict) or row.get("name") != "app.core.operation_log":
            return None
        message = row.get("message")
    else:
        marker = CELERY_PREFIX.match(payload)
        message = payload[marker.end():] if marker else None
    if not isinstance(message, str):
        return None
    event, _, details = message.strip().partition(" ")
    fields = dict(re.findall(r"(?:^| )([a-z_]+)=([^ ]+)", details))
    if event == "api.request.finished":
        status = fields.get("status", "")
        route = fields.get("route", "")
        method = fields.get("method", "")
        if not re.fullmatch(r"429|5[0-9]{2}", status) or not ROUTE.fullmatch(route):
            return None
        if method not in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "OTHER"}:
            return None
        activity = f"{method} {route}"
        outcome = status
    elif event in TERMINAL:
        field, accepted = TERMINAL[event]
        outcome = fields.get(field, "") if field else (
            "reconciliation_required" if event == "generation.reconciliation.held" else "failed"
        )
        if field and outcome not in accepted:
            return None
        if event == "worker.task.finished":
            activity = fields.get("task", "")
            if not LABEL.fullmatch(activity):
                return None
        else:
            stage = fields.get("stage", "")
            activity = f"{event} / {stage}" if LABEL.fullmatch(stage) else event
    else:
        return None
    code = next((value for key in ("error_code", "cause_class")
                 if LABEL.fullmatch(value := fields.get(key, ""))), "unclassified")
    correlation = next((value for key in ("request_id", "job_id", "task_id")
                        if IDENTIFIER.fullmatch(value := fields.get(key, ""))), None)
    release = fields.get("release_sha", "")
    if not RELEASE.fullmatch(release):
        release = None
    result = {
        "time": timestamp, "event": event, "activity": activity,
        "outcome": outcome, "code": code, "correlation": correlation, "release": release,
    }
    if event == "generation.reconciliation.held":
        for key, pattern in (("stage", LABEL), ("phase", LABEL), ("problem_field", FIELD_PATH)):
            if pattern.fullmatch(value := fields.get(key, "")):
                result[key] = value
    return result


def collect(since: str, until: str) -> dict:
    names = subprocess.check_output(
        ["docker", "ps", "-a", "--format", "{{.Names}}"], text=True, timeout=8
    ).splitlines()
    sources = sorted({name for name in names if PRODUCTION_CONTAINER.fullmatch(name)})
    if not sources:
        raise RuntimeError("no_production_log_sources")
    grouped = {}
    scanned = 0
    for source in sources:
        command = ["timeout", "20s", "docker", "logs", "--since", since, "--until", until, "--timestamps", source]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                              encoding="utf-8", errors="replace") as output:
            assert output.stdout is not None
            for line in output.stdout:
                scanned += 1
                if not (event := parse_event(line)):
                    continue
                key = (event["event"], event["activity"], event["outcome"], event["code"])
                diagnostic = {name: event[name] for name in ("stage", "phase", "problem_field") if name in event}
                if diagnostic:
                    key += tuple(f"{name}={value}" for name, value in diagnostic.items())
                entry = grouped.setdefault(key, {
                    "event": key[0], "activity": key[1], "outcome": key[2], "code": key[3],
                    **diagnostic,
                    "count": 0, "first_seen": event["time"], "last_seen": event["time"], "examples": [],
                })
                entry["count"] += 1
                entry["first_seen"] = min(entry["first_seen"], event["time"])
                entry["last_seen"] = max(entry["last_seen"], event["time"])
                if len(entry["examples"]) < 3:
                    entry["examples"].append({k: event[k] for k in ("time", "correlation", "release")})
            if output.wait():
                raise RuntimeError("production_log_read_failed")
    if not scanned:
        raise RuntimeError("no_log_lines_in_window")
    for key, entry in grouped.items():
        entry["fingerprint"] = hashlib.sha256("\0".join(key).encode()).hexdigest()[:12]
    return {"since": since, "until": until, "sources": len(sources), "log_lines_scanned": scanned,
            "groups": sorted(grouped.values(), key=lambda item: (-item["count"], item["activity"]))}


def read_journal(path: Path) -> tuple[list[dict], datetime | None]:
    if not path.exists():
        return [], None
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    until = datetime.fromisoformat(rows[-1]["until"]) if rows else None
    return rows, until


def atomic_write(path: Path, content: str) -> None:
    scratch = path.with_suffix(path.suffix + ".next")
    scratch.write_text(content, encoding="utf-8")
    scratch.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journal-dir", type=Path)
    parser.add_argument("--collect", nargs=2, metavar=("SINCE", "UNTIL"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.collect:
        print(json.dumps(collect(*args.collect)))
        return
    if args.journal_dir is None:
        parser.error("--journal-dir is required")
    home = args.journal_dir
    home.mkdir(parents=True, exist_ok=True)
    journal = home / "production-error-journal.jsonl"
    lock = home / ".collection.lock"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        rows, last_until = read_journal(journal)
        until = datetime.now(timezone.utc) - timedelta(seconds=5)
        earliest = until - timedelta(hours=48)
        desired = last_until or until - timedelta(hours=12)
        if desired >= until:
            raise RuntimeError("journal_is_ahead_of_clock")
        since = max(desired, earliest)
        dates = [d.isoformat(timespec="microseconds") for d in (since, until)]
        result = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "kamilya-vm126",
             "sudo -n python3 - --collect " + " ".join(dates)],
            input=Path(__file__).read_bytes(), capture_output=True, timeout=100,
        )
        if result.returncode:
            raise RuntimeError("production_read_failed; cursor_preserved")
        batch = json.loads(result.stdout)
        assert [batch["since"], batch["until"]] == dates and batch["sources"] > 0
        if desired < since:
            batch["unread_gap_from"] = desired.isoformat()
        rows.append(batch)
        atomic_write(journal, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
        totals = Counter()
        for row in batch["groups"]:
            totals[row["event"]] += row["count"]
        print(json.dumps({"window": dates, "sources": batch["sources"], "counts": totals,
                          "unread_gap_from": batch.get("unread_gap_from"), "groups": batch["groups"]},
                         ensure_ascii=False))
    finally:
        lock.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, ValueError, RuntimeError) as error:
        detail = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        sys.exit(f"Customer error review failed: {detail}")
