"""S3-compatible object storage for proctoring media.

Two jobs only:

* presign a browser upload so video never travels through the API;
* verify, read and delete objects on the server side.

Signing is AWS Signature V4 in query-string form. It is implemented here rather
than pulled in as a dependency: the backend needs presigning only, and the
canonical request is covered by unit tests. Correctness against a live MinIO is
part of the M0 checklist (docs/plans/2026-12-07_proctoring-media-plan.md).
"""

from __future__ import annotations

import hashlib
import hmac
from datetime import UTC, datetime
from typing import BinaryIO
from urllib.parse import quote, urlsplit

import httpx

from app.core.storage import StorageBackend, StorageUnavailableError

_ALGORITHM = "AWS4-HMAC-SHA256"
_UNSIGNED_PAYLOAD = "UNSIGNED-PAYLOAD"
_MAX_EXPIRES_SECONDS = 604800
_SHA256_EMPTY = hashlib.sha256(b"").hexdigest()


def _quote(value: str) -> str:
    """RFC 3986 encoding as required by SigV4 canonicalisation."""

    return quote(str(value), safe="-_.~")


def canonical_uri(bucket: str, key: str, *, path_style: bool = True) -> str:
    """Object path used in the canonical request, already encoded."""

    normalized = key.lstrip("/")
    encoded_key = "/".join(_quote(part) for part in normalized.split("/"))
    if path_style:
        return f"/{_quote(bucket)}/{encoded_key}"
    return f"/{encoded_key}"


def canonical_query(params: dict[str, str]) -> str:
    return "&".join(f"{_quote(name)}={_quote(value)}" for name, value in sorted(params.items()))


def canonical_request(
    *,
    method: str,
    bucket: str,
    key: str,
    host: str,
    params: dict[str, str],
    path_style: bool = True,
) -> tuple[str, str]:
    """Build (canonical request, signed headers) for a presigned upload.

    Only ``host`` is signed: a browser sends its own ``Content-Type`` and
    checksum headers, and signing those would make the URL brittle.
    """

    uri = canonical_uri(bucket, key, path_style=path_style)
    query = canonical_query(params)
    signed_headers = "host"
    request = "\n".join(
        [
            method,
            uri,
            query,
            f"host:{host}\n",
            signed_headers,
            _UNSIGNED_PAYLOAD,
        ]
    )
    return request, signed_headers


def _signing_key(secret_key: str, datestamp: str, region: str) -> bytes:
    date_key = hmac.new(f"AWS4{secret_key}".encode(), datestamp.encode(), hashlib.sha256).digest()
    region_key = hmac.new(date_key, region.encode(), hashlib.sha256).digest()
    service_key = hmac.new(region_key, b"s3", hashlib.sha256).digest()
    return hmac.new(service_key, b"aws4_request", hashlib.sha256).digest()


def presigned_url(
    *,
    endpoint: str,
    region: str,
    bucket: str,
    access_key: str,
    secret_key: str,
    key: str,
    method: str = "PUT",
    expires_in: int = 900,
    path_style: bool = True,
    now: datetime | None = None,
) -> str:
    """Return a SigV4 presigned URL for one object and one HTTP method."""

    moment = now or datetime.now(UTC)
    ttl = max(1, min(int(expires_in), _MAX_EXPIRES_SECONDS))
    amz_date = moment.strftime("%Y%m%dT%H%M%SZ")
    datestamp = moment.strftime("%Y%m%d")
    parts = urlsplit(endpoint)
    if not parts.scheme or not parts.netloc:
        raise ValueError(f"S3 endpoint must be absolute: {endpoint!r}")
    host = parts.netloc
    scope = f"{datestamp}/{region}/s3/aws4_request"
    params = {
        "X-Amz-Algorithm": _ALGORITHM,
        "X-Amz-Credential": f"{access_key}/{scope}",
        "X-Amz-Date": amz_date,
        "X-Amz-Expires": str(ttl),
        "X-Amz-SignedHeaders": "host",
    }
    request, _ = canonical_request(
        method=method.upper(),
        bucket=bucket,
        key=key,
        host=host,
        params=params,
        path_style=path_style,
    )
    string_to_sign = "\n".join(
        [
            _ALGORITHM,
            amz_date,
            scope,
            hashlib.sha256(request.encode()).hexdigest(),
        ]
    )
    signature = hmac.new(
        _signing_key(secret_key, datestamp, region),
        string_to_sign.encode(),
        hashlib.sha256,
    ).hexdigest()
    query = canonical_query(params)
    return f"{parts.scheme}://{host}{canonical_uri(bucket, key, path_style=path_style)}?{query}&X-Amz-Signature={signature}"


class S3StorageBackend(StorageBackend):
    """Private bucket on a self-hosted S3-compatible service.

    Presigned HEAD/GET/DELETE are used for server-side calls so there is a
    single signing path to audit.
    """

    def __init__(
        self,
        *,
        endpoint: str,
        bucket: str,
        access_key: str,
        secret_key: str,
        region: str = "us-east-1",
        path_style: bool = True,
        presign_ttl: int = 900,
        timeout: float = 20.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if not endpoint or not bucket or not access_key or not secret_key:
            raise ValueError("S3 storage requires endpoint, bucket and credentials")
        self._endpoint = endpoint.rstrip("/")
        self._bucket = bucket
        self._access_key = access_key
        self._secret_key = secret_key
        self._region = region
        self._path_style = path_style
        self._presign_ttl = max(1, min(int(presign_ttl), _MAX_EXPIRES_SECONDS))
        self._timeout = timeout
        self._transport = transport

    @property
    def name(self) -> str:
        return f"s3(bucket={self._bucket})"

    def _client(self) -> httpx.Client:
        return httpx.Client(timeout=self._timeout, transport=self._transport)

    def _url(self, method: str, key: str, expires_in: int | None = None) -> str:
        return presigned_url(
            endpoint=self._endpoint,
            region=self._region,
            bucket=self._bucket,
            access_key=self._access_key,
            secret_key=self._secret_key,
            key=key,
            method=method,
            expires_in=expires_in or self._presign_ttl,
            path_style=self._path_style,
        )

    def put_url(self, key: str, expires_in: int | None = None) -> str:
        """URL a browser can PUT a segment to, without the API carrying bytes."""

        return self._url("PUT", key, expires_in)

    def get_url(self, key: str, expires_in: int = 300) -> str | None:
        return self._url("GET", key, expires_in)

    def head(self, key: str) -> dict[str, object] | None:
        """Object metadata, or None when the object is absent.

        ``checksum_sha256`` is present only when the upload carried the
        checksum header; otherwise the caller verifies by streaming.
        """

        try:
            with self._client() as client:
                response = client.head(self._url("HEAD", key, 60))
        except httpx.HTTPError as exc:
            raise StorageUnavailableError(f"S3 head failed for {key}") from exc
        if response.status_code == 404:
            return None
        if response.status_code >= 400:
            raise StorageUnavailableError(f"S3 head returned {response.status_code} for {key}")
        length = response.headers.get("content-length")
        return {
            "size": int(length) if length is not None else None,
            "etag": response.headers.get("etag"),
            "checksum_sha256": response.headers.get("x-amz-checksum-sha256"),
            "content_type": response.headers.get("content-type"),
        }

    def exists(self, key: str) -> bool:
        return self.head(key) is not None

    def put_bytes(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        try:
            with self._client() as client:
                response = client.put(
                    self._url("PUT", key),
                    content=data,
                    headers={"Content-Type": content_type},
                )
        except httpx.HTTPError as exc:
            raise StorageUnavailableError(f"S3 upload failed for {key}") from exc
        if response.status_code >= 400:
            raise StorageUnavailableError(f"S3 upload returned {response.status_code} for {key}")
        return key

    def put_file(self, key: str, source: BinaryIO, content_type: str = "application/octet-stream") -> str:
        source.seek(0)
        return self.put_bytes(key, source.read(), content_type)

    def get_bytes(self, key: str) -> bytes | None:
        try:
            with self._client() as client:
                response = client.get(self._url("GET", key, 60))
        except httpx.HTTPError as exc:
            raise StorageUnavailableError(f"S3 download failed for {key}") from exc
        if response.status_code == 404:
            return None
        if response.status_code >= 400:
            raise StorageUnavailableError(f"S3 download returned {response.status_code} for {key}")
        return response.content

    def delete_bytes(self, key: str) -> bool:
        try:
            with self._client() as client:
                response = client.delete(self._url("DELETE", key, 60))
        except httpx.HTTPError as exc:
            raise StorageUnavailableError(f"S3 delete failed for {key}") from exc
        if response.status_code == 404:
            return True
        if response.status_code >= 400:
            raise StorageUnavailableError(f"S3 delete returned {response.status_code} for {key}")
        return True


def verify_sha256(data: bytes, expected: str) -> bool:
    """Constant-time comparison used when the backend has no stored checksum."""

    return hmac.compare_digest(hashlib.sha256(data).hexdigest(), expected.lower())


def empty_payload_hash() -> str:
    """SHA-256 of an empty body, exposed for header-signed callers."""

    return _SHA256_EMPTY
