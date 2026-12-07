"""Live check of the media storage backend (run against a real S3 endpoint).

Exercises the exact browser path the proctoring client uses: presigned PUT,
server-side HEAD verification, presigned GET, and a link that must stop serving
after deletion. It does not touch the database, so it can be run before any
migration is applied.

    set S3_ENDPOINT_URL=... S3_BUCKET=... S3_ACCESS_KEY_ID=... \
        S3_SECRET_ACCESS_KEY=... S3_REGION=...
    python scripts/dev/check_media_storage_live.py

Exit code 0 means every step behaved; 1 means at least one did not.
"""

from __future__ import annotations

import hashlib
import os
import sys
import uuid
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "apps" / "api"))

from app.core.storage.s3 import S3StorageBackend  # noqa: E402

ORIGIN = os.environ.get("MEDIA_CHECK_ORIGIN", "https://app.kml.kz")
CONTENT = b"kamilya proctoring segment\n" * 64


def main() -> int:
    required = ["S3_ENDPOINT_URL", "S3_BUCKET", "S3_ACCESS_KEY_ID", "S3_SECRET_ACCESS_KEY"]
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        print(f"missing env: {', '.join(missing)}")
        return 1

    storage = S3StorageBackend(
        endpoint=os.environ["S3_ENDPOINT_URL"],
        bucket=os.environ["S3_BUCKET"],
        access_key=os.environ["S3_ACCESS_KEY_ID"],
        secret_key=os.environ["S3_SECRET_ACCESS_KEY"],
        region=os.environ.get("S3_REGION", "us-east-1"),
        path_style=True,
        presign_ttl=900,
    )
    key = f"check/{uuid.uuid4().hex}.webm"
    expected = hashlib.sha256(CONTENT).hexdigest()
    failures: list[str] = []

    def record(step: str, ok: bool, detail: str = "") -> None:
        print(f"{'PASS' if ok else 'FAIL'}  {step}{'  ' + detail if detail else ''}")
        if not ok:
            failures.append(step)

    print(f"endpoint: {os.environ['S3_ENDPOINT_URL']}  bucket: {storage.name}")

    # 1. Browser-style direct upload through a presigned PUT.
    put_url = storage.put_url(key, 300)
    with httpx.Client(timeout=20.0) as client:
        put = client.put(put_url, content=CONTENT, headers={"Content-Type": "video/webm"})
        record("presigned PUT accepted", put.status_code < 300, f"status={put.status_code}")

        # 2. The server confirms the object by reading it back, not by trusting the client.
        meta = storage.head(key)
        record(
            "HEAD reports the uploaded size",
            meta is not None and meta.get("size") == len(CONTENT),
            f"size={meta.get('size') if meta else None} expected={len(CONTENT)}",
        )

        # 3. Presigned GET returns the same bytes.
        get_url = storage.get_url(key, 300) or ""
        got = client.get(get_url)
        record(
            "presigned GET returns identical bytes",
            got.status_code == 200 and hashlib.sha256(got.content).hexdigest() == expected,
            f"status={got.status_code}",
        )

        # 4. CORS preflight for the browser upload origin.
        preflight = client.options(
            get_url,
            headers={
                "Origin": ORIGIN,
                "Access-Control-Request-Method": "PUT",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        allow_origin = preflight.headers.get("access-control-allow-origin")
        record(
            "CORS preflight allows the app origin",
            preflight.status_code < 300 and allow_origin in {ORIGIN, "*"},
            f"status={preflight.status_code} allow-origin={allow_origin}",
        )

        # 5. A previously issued link must stop serving a deleted object.
        record("delete succeeds", storage.delete_bytes(key))
        stale = client.get(get_url)
        record(
            "stale link returns 404 after delete",
            stale.status_code == 404,
            f"status={stale.status_code}",
        )
        record("HEAD reports absence", storage.head(key) is None)

    print()
    if failures:
        print(f"{len(failures)} step(s) failed: {', '.join(failures)}")
        return 1
    print("all storage checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
