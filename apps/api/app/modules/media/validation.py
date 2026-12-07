"""Upload verification rules, kept pure so they can be tested without a bucket."""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import re

_HEX64 = re.compile(r"^[0-9a-f]{64}$")

SEGMENT_MISSING = "segment_missing"
SEGMENT_SIZE_MISMATCH = "segment_size_mismatch"
SEGMENT_CHECKSUM_MISMATCH = "segment_checksum_mismatch"
SEGMENT_TOO_LARGE = "segment_too_large"

MAX_SEGMENT_BYTES = 8 * 1024 * 1024


def normalize_checksum(value: str | None) -> str | None:
    """Return a hex SHA-256 from either hex or base64 input.

    S3 returns ``x-amz-checksum-sha256`` as base64 while the database and the
    client contract use hex; normalising here keeps both sides comparable.
    """

    if not value:
        return None
    candidate = value.strip()
    if _HEX64.match(candidate.lower()):
        return candidate.lower()
    try:
        raw = base64.b64decode(candidate, validate=True)
    except (binascii.Error, ValueError):
        return None
    if len(raw) != 32:
        return None
    return raw.hex()


def verify_uploaded_segment(
    *,
    reported_size: int | None,
    expected_size: int,
    reported_checksum: str | None,
    expected_checksum: str,
    downloaded: bytes | None = None,
) -> tuple[bool, str | None]:
    """Decide whether a stored object is the segment the client claims.

    ``downloaded`` is required when the backend does not report a checksum:
    the server hashes the bytes itself instead of trusting the client.
    """

    if reported_size is None:
        return False, SEGMENT_MISSING
    if int(reported_size) != int(expected_size):
        return False, SEGMENT_SIZE_MISMATCH
    if int(reported_size) > MAX_SEGMENT_BYTES:
        return False, SEGMENT_TOO_LARGE

    actual = normalize_checksum(reported_checksum)
    if actual is None and downloaded is not None:
        actual = hashlib.sha256(downloaded).hexdigest()
    if actual is None:
        return False, SEGMENT_CHECKSUM_MISMATCH
    if not hmac.compare_digest(actual, expected_checksum.lower()):
        return False, SEGMENT_CHECKSUM_MISMATCH
    return True, None
