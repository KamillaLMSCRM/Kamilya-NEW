"""Local-only, injected-transport staging contract for the VM126 DEV worker env."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from scripts.ops.kz_remote_exec import (
    StageResult,
    VM126,
    assert_canonical_trust_paths,
    proxy_credentials,
    run_channel,
)
from scripts.ops.vm126_dev_worker_env_receiver import validate_payload

RELEASE_RE = re.compile(r"^[0-9a-f]{40}$")
RECEIVER_PATH = "/opt/kamilya-dev-worker/releases/vm126_dev_worker_env_receiver-v2.py"
RECEIVER_SHA = "a7470cca32295122245796acf17c9f8d6e3c7b904f417ac78b8ee069354b61ae"
RECEIVER_PATH_V3 = (
    "/opt/kamilya-dev-worker/releases/vm126_dev_worker_env_receiver-v3.py"
)
RECEIVER_SHA_V3 = "5561169088dfdeade62f4566d468cfb0ae0d4587513138163efc892748db790a"
RECEIVER_PATH_V4 = (
    "/opt/kamilya-dev-worker/releases/vm126_dev_worker_env_receiver-v4.py"
)
RECEIVER_SHA_V4 = "4310ca718a53b48988a28501fa76517aa560e0e2246f0ec7b69821f4113ebc81"
RECEIVER_PATH_V5 = (
    "/opt/kamilya-dev-worker/releases/vm126_dev_worker_env_receiver-v5.py"
)
RECEIVER_SHA_V5 = "493f801fda8fb57d8aabfc2261fa7d23cb896069c001b464fe8d420b086bebe7"
RECEIVER_PATH_V6 = "/opt/kamilya-dev-worker/releases/vm126_dev_worker_env_receiver-v6.py"
RECEIVER_SHA_V6 = "133ae5b74de1164d933eb379cea2ad0cdfe1751ec34f5759b3df62724f7e6f6b"
RECEIVER_PATH_V7 = "/opt/kamilya-dev-worker/releases/vm126_dev_worker_env_receiver-v7.py"
RECEIVER_SHA_V7 = "7a6d03b7c472b3b27f9f24ee793823a52505936d1c8983fef2ac19e0f29fbc24"
STATUS_RE = re.compile(
    r"^STATUS\|status=(installed|already_present)\|release_sha=([0-9a-f]{40})\|payload_sha256=([0-9a-f]{64})\|keycount=([1-9][0-9]{0,2})$"
)


def canonical_transport_preflight(env_file: Path, known_hosts: Path) -> tuple[str, str]:
    """Validate canonical paths and return non-secret proxy identity only."""
    assert_canonical_trust_paths(env_file, known_hosts)
    host, username, _password = proxy_credentials(env_file)
    return host, username


def stage_payload(
    payload: bytes,
    release_sha: str,
    receiver_sha: str,
    runner: Callable[[str, bytes], StageResult],
    timeout: int = 30,
) -> dict[str, str]:
    if (
        not isinstance(timeout, int)
        or isinstance(timeout, bool)
        or not 1 <= timeout <= 120
    ):
        raise ValueError("timeout_invalid")
    if not RELEASE_RE.fullmatch(release_sha) or not re.fullmatch(
        r"[0-9a-f]{64}", receiver_sha
    ):
        raise ValueError("identity_format_invalid")
    payload_hash = hashlib.sha256(payload).hexdigest()
    validated = validate_payload(payload, release_sha, payload_hash)
    managed = b"AI_MANAGED_LUNA_QA_DEV_ENABLED=true\n" in payload.splitlines(
        keepends=True
    )
    native = all(
        flag in payload.splitlines(keepends=True)
        for flag in (
            b"AI_DIRECT_LUNA_QA_DEV_ENABLED=false\n",
            b"AI_MANAGED_LUNA_QA_DEV_ENABLED=false\n",
            b"AI_QA_LUNA_DEV_ENABLED=false\n",
            b"AI_QA_LUNA_PENDING_JOURNAL_DEV_ENABLED=false\n",
        )
    )
    isolated = (
        managed
        and b"CHATGPT_RESERVE_URL=http://172.17.0.1:19000/v1\n"
        in payload.splitlines(keepends=True)
    )
    local = b"AI_QA_LOCAL_DEEPSEEK_DEV_ENABLED=true\n" in payload.splitlines(keepends=True)
    media = b"CELERY_QUEUES=ai,documents,maintenance,media" in payload.splitlines()
    receiver_path = (
        RECEIVER_PATH_V7 if media else RECEIVER_PATH_V6 if local else
        RECEIVER_PATH_V5
        if native
        else RECEIVER_PATH_V4
        if isolated
        else RECEIVER_PATH_V3
        if managed
        else RECEIVER_PATH
    )
    expected_receiver_sha = (
        RECEIVER_SHA_V7 if media else RECEIVER_SHA_V6 if local else
        RECEIVER_SHA_V5
        if native
        else RECEIVER_SHA_V4
        if isolated
        else RECEIVER_SHA_V3
        if managed
        else RECEIVER_SHA
    )
    if receiver_sha != expected_receiver_sha:
        raise ValueError("receiver_identity_invalid")
    identity = runner(VM126.command(timeout, "hostname"), b"")
    if (
        identity.exit_code != 0
        or identity.stdout.decode("ascii", "ignore").strip().casefold()
        != VM126.expected_hostname.casefold()
    ):
        raise RuntimeError("target_identity_mismatch")
    receiver_check = runner(
        VM126.command(timeout, "sudo", "-n", "sha256sum", receiver_path), b""
    )
    if receiver_check.exit_code != 0 or receiver_check.stdout.decode(
        "ascii", "ignore"
    ).split()[:1] != [receiver_sha]:
        raise RuntimeError("receiver_hash_mismatch")
    command = VM126.command(
        timeout,
        "sudo",
        "-n",
        "python3",
        receiver_path,
        "--release-sha",
        release_sha,
        "--expected-payload-sha256",
        payload_hash,
    )
    result = runner(command, payload)
    if result.exit_code != 0 or result.stderr:
        raise RuntimeError("receiver_install_failed")
    try:
        if result.stdout.count(b"\n") != 1 or not result.stdout.endswith(b"\n"):
            raise RuntimeError("receiver_output_invalid")
        line = result.stdout[:-1].decode("ascii")
    except UnicodeDecodeError as exc:
        raise RuntimeError("receiver_output_invalid") from exc
    match = STATUS_RE.fullmatch(line)
    if (
        not match
        or match.group(2) != release_sha
        or match.group(3) != payload_hash
        or match.group(4) != validated["keycount"]
    ):
        raise RuntimeError("receiver_output_invalid")
    return {
        "status": match.group(1),
        "release_sha": match.group(2),
        "payload_sha256": match.group(3),
        "keycount": match.group(4),
    }


def stage_over_client(
    client: Any, payload: bytes, release_sha: str, receiver_sha: str, timeout: int = 30
) -> dict[str, str]:
    return stage_payload(
        payload,
        release_sha,
        receiver_sha,
        lambda command, body: run_channel(client, command, body, timeout),
        timeout,
    )
