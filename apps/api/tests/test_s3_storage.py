"""Contract tests for the S3 media backend.

The signing code is hand-written, so the canonical request is pinned here:
that is where SigV4 bugs live. A live MinIO check stays in the M0 checklist.
"""

import hashlib
from datetime import UTC, datetime

import httpx
import pytest

from app.core.storage import StorageUnavailableError
from app.core.storage.s3 import (
    S3StorageBackend,
    canonical_query,
    canonical_request,
    canonical_uri,
    presigned_url,
    verify_sha256,
)

FIXED_NOW = datetime(2026, 12, 7, 9, 30, 0, tzinfo=UTC)

CREDENTIALS = {
    "endpoint": "https://media-dev.kml.kz",
    "region": "kz-1",
    "bucket": "proctoring",
    "access_key": "AKIAEXAMPLE",
    "secret_key": "secret-example-key",
}


def test_object_path_is_encoded_and_keeps_separators():
    assert canonical_uri("proctoring", "t1/s1/front/1/000001") == "/proctoring/t1/s1/front/1/000001"
    assert canonical_uri("proctoring", "t 1/s1/000002") == "/proctoring/t%201/s1/000002"


def test_virtual_host_style_drops_bucket_from_path():
    assert canonical_uri("proctoring", "t1/s1", path_style=False) == "/t1/s1"


def test_query_is_sorted_and_rfc3986_encoded():
    assert canonical_query({"b": "2", "a": "1"}) == "a=1&b=2"
    assert canonical_query({"X-Amz-Credential": "AK/20261207/kz-1/s3/aws4_request"}) == (
        "X-Amz-Credential=AK%2F20261207%2Fkz-1%2Fs3%2Faws4_request"
    )


def test_canonical_request_signs_only_host():
    request, signed = canonical_request(
        method="PUT",
        bucket="proctoring",
        key="t1/s1/front/1/000001",
        host="media-dev.kml.kz",
        params={"X-Amz-Expires": "900"},
    )
    lines = request.split("\n")
    assert lines[0] == "PUT"
    assert lines[1] == "/proctoring/t1/s1/front/1/000001"
    assert lines[2] == "X-Amz-Expires=900"
    assert lines[3] == "host:media-dev.kml.kz"
    # SigV4 canonical headers end with a newline; the join leaves the required
    # blank line between the header block and the signed-header list.
    assert lines[4] == ""
    assert lines[5] == "host"
    assert lines[6] == "UNSIGNED-PAYLOAD"
    assert signed == "host"


def test_presigned_url_is_deterministic_for_a_fixed_clock():
    first = presigned_url(key="t1/s1/front/1/000001", now=FIXED_NOW, **CREDENTIALS)
    second = presigned_url(key="t1/s1/front/1/000001", now=FIXED_NOW, **CREDENTIALS)
    assert first == second
    assert first.startswith("https://media-dev.kml.kz/proctoring/t1/s1/front/1/000001?")
    assert "X-Amz-Algorithm=AWS4-HMAC-SHA256" in first
    assert "X-Amz-Date=20261207T093000Z" in first
    assert "X-Amz-Expires=900" in first
    signature = first.rsplit("X-Amz-Signature=", 1)[1]
    assert len(signature) == 64
    int(signature, 16)


def test_signature_changes_with_key_secret_and_method():
    base = dict(key="t1/s1/front/1/000001", now=FIXED_NOW, **CREDENTIALS)
    reference = presigned_url(**base)
    other_key = presigned_url(**{**base, "key": "t1/s1/front/1/000002"})
    other_secret = presigned_url(**{**base, "secret_key": "another-secret"})
    other_method = presigned_url(**{**base, "method": "GET"})
    assert len({reference, other_key, other_secret, other_method}) == 4


def test_expiry_is_clamped_to_s3_limits():
    url = presigned_url(key="k", now=FIXED_NOW, expires_in=9_999_999, **CREDENTIALS)
    assert "X-Amz-Expires=604800" in url


def test_endpoint_must_be_absolute():
    with pytest.raises(ValueError):
        presigned_url(key="k", endpoint="media-dev.kml.kz", region="kz-1", bucket="b",
                      access_key="a", secret_key="s", now=FIXED_NOW)


def test_sha256_verification_is_exact():
    digest = hashlib.sha256(b"segment").hexdigest()
    assert verify_sha256(b"segment", digest) is True
    assert verify_sha256(b"segment", digest.upper()) is True
    assert verify_sha256(b"segment ", digest) is False


def _backend(handler) -> S3StorageBackend:
    return S3StorageBackend(
        endpoint=CREDENTIALS["endpoint"],
        bucket=CREDENTIALS["bucket"],
        access_key=CREDENTIALS["access_key"],
        secret_key=CREDENTIALS["secret_key"],
        region=CREDENTIALS["region"],
        transport=httpx.MockTransport(handler),
    )


def test_head_returns_size_and_stored_checksum():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "HEAD"
        return httpx.Response(
            200,
            headers={
                "content-length": "1048576",
                "etag": '"abc"',
                "x-amz-checksum-sha256": "deadbeef",
                "content-type": "video/webm",
            },
        )

    assert _backend(handler).head("k") == {
        "size": 1048576,
        "etag": '"abc"',
        "checksum_sha256": "deadbeef",
        "content_type": "video/webm",
    }


def test_head_missing_object_is_none():
    transport = httpx.MockTransport(lambda request: httpx.Response(404))
    backend = S3StorageBackend(
        endpoint=CREDENTIALS["endpoint"], bucket="proctoring", access_key="a", secret_key="s",
        transport=transport,
    )
    assert backend.head("k") is None
    assert backend.exists("k") is False


def test_server_error_becomes_storage_unavailable():
    transport = httpx.MockTransport(lambda request: httpx.Response(503))
    backend = S3StorageBackend(
        endpoint=CREDENTIALS["endpoint"], bucket="proctoring", access_key="a", secret_key="s",
        transport=transport,
    )
    with pytest.raises(StorageUnavailableError):
        backend.head("k")
    with pytest.raises(StorageUnavailableError):
        backend.get_bytes("k")


def test_delete_reports_success_and_missing_equally():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "DELETE"
        return httpx.Response(204)

    assert _backend(handler).delete_bytes("k") is True
    missing = httpx.MockTransport(lambda request: httpx.Response(404))
    backend = S3StorageBackend(
        endpoint=CREDENTIALS["endpoint"], bucket="proctoring", access_key="a", secret_key="s",
        transport=missing,
    )
    assert backend.delete_bytes("k") is True
