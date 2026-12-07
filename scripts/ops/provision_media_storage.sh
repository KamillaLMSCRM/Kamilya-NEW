#!/usr/bin/env bash
# Provision the DEV proctoring media store: Garage on the CT141 LXC.
#
# Garage replaced MinIO here because the MinIO community edition was archived in
# April 2026 and AIStor Free forbids production use (see ERRORS.md,
# MEDIA-STORAGE-001). Garage speaks the S3 API, supports presigned URLs, CORS and
# prefix-based expiration, and needs no licence.
#
# Idempotent: re-running keeps the cluster layout, the access key, the bucket,
# the CORS rules and the lifecycle rule. Secrets are written to a root-only file
# and never printed.
#
# Usage on the media host:
#   scp scripts/ops/provision_media_storage.sh root@host:/tmp/
#   ssh root@host 'bash /tmp/provision_media_storage.sh'
#
# Afterwards run the acceptance check from an environment that can import the
# API package: python scripts/dev/check_media_storage_live.py

set -euo pipefail

BUCKET="${BUCKET:-proctoring-dev}"
KEY_NAME="${KEY_NAME:-kamilya-media}"
CONF="${CONF:-/etc/garage.toml}"
DATA_ROOT="${DATA_ROOT:-/data/garage}"
ENV_FILE="${ENV_FILE:-/root/kamilya-proctoring-storage.env}"
GARAGE="${GARAGE:-/usr/local/bin/garage}"
MC="${MC:-/usr/local/bin/mc}"
S3_PORT="${S3_PORT:-3900}"
ADMIN_PORT="${ADMIN_PORT:-3903}"
GARAGE_VERSION="${GARAGE_VERSION:-v2.6.0}"
NODE_CAPACITY="${NODE_CAPACITY:-120G}"
# Garage accepts us-east-1, which S3 clients assume when they read the bucket
# location. A different region makes every client fail before it signs anything.
S3_REGION="${S3_REGION:-us-east-1}"
ALLOWED_ORIGINS="${ALLOWED_ORIGINS:-https://app.kml.kz https://www.kml.kz http://localhost:3000 http://localhost:3001}"
TRIAL_PREFIX_TTL_DAYS="${TRIAL_PREFIX_TTL_DAYS:-1}"

say() { printf '%s\n' "$*"; }

# --- retire a previous MinIO install if this host still has one ----------
if systemctl list-unit-files 2>/dev/null | grep -q '^minio.service'; then
  systemctl disable --now minio >/dev/null 2>&1 || true
  rm -f /etc/systemd/system/minio.service
  systemctl daemon-reload
fi
rm -rf /data/minio /etc/minio
rm -f /usr/local/bin/minio
if id -u minio >/dev/null 2>&1; then userdel minio >/dev/null 2>&1 || true; fi

# --- service user, data directories, binary -----------------------------
if ! id -u garage >/dev/null 2>&1; then
  useradd --system --home "$DATA_ROOT" --shell /usr/sbin/nologin garage
fi
install -d -o garage -g garage -m 0750 "$DATA_ROOT" "$DATA_ROOT/meta" "$DATA_ROOT/data"

if [ ! -x "$GARAGE" ]; then
  wget -q -O /tmp/garage \
    "https://garagehq.deuxfleurs.fr/_releases/${GARAGE_VERSION}/x86_64-unknown-linux-musl/garage"
  install -m 0755 /tmp/garage "$GARAGE"
fi
say "garage: $("$GARAGE" --version 2>&1 | head -1)"

# --- configuration ------------------------------------------------------
if [ ! -f "$CONF" ]; then
  RPC_SECRET="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"
  umask 077
  cat >"$CONF" <<EOF
metadata_dir = "$DATA_ROOT/meta"
data_dir = "$DATA_ROOT/data"
replication_factor = 1
rpc_bind_addr = "127.0.0.1:3901"
rpc_public_addr = "127.0.0.1:3901"
rpc_secret = "$RPC_SECRET"

[s3_api]
s3_region = "$S3_REGION"
api_bind_addr = "0.0.0.0:$S3_PORT"

[s3_web]
bind_addr = "127.0.0.1:3902"

[admin]
api_bind_addr = "127.0.0.1:$ADMIN_PORT"
EOF
  chown root:garage "$CONF"
  chmod 0640 "$CONF"
fi

# --- systemd unit -------------------------------------------------------
cat >/etc/systemd/system/garage.service <<'EOF'
[Unit]
Description=Garage S3 (Kamilya proctoring media)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=garage
Group=garage
ExecStart=/usr/local/bin/garage -c /etc/garage.toml server
Restart=always
RestartSec=5
LimitNOFILE=65536
NoNewPrivileges=true
ProtectSystem=full
ReadWritePaths=/data/garage
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable garage >/dev/null 2>&1 || true
systemctl restart garage
sleep 5
say "garage.service: $(systemctl is-active garage)"

# --- single-node layout -------------------------------------------------
NODE_ID="$("$GARAGE" -c "$CONF" status 2>/dev/null | grep -oE '^[0-9a-f]{16,64}' | head -1 || true)"
if [ -z "$NODE_ID" ]; then
  say "FATAL: node id not found in garage status"
  "$GARAGE" -c "$CONF" status || true
  exit 1
fi
say "node: ${NODE_ID:0:16}..."
LAYOUT_VERSION="$("$GARAGE" -c "$CONF" layout show 2>/dev/null | grep -oE 'layout version: [0-9]+' | grep -oE '[0-9]+' | head -1 || true)"
if [ "${LAYOUT_VERSION:-0}" = "0" ]; then
  "$GARAGE" -c "$CONF" layout assign -z dc1 -c "$NODE_CAPACITY" "$NODE_ID"
  "$GARAGE" -c "$CONF" layout apply --version 1
else
  say "layout already at version $LAYOUT_VERSION"
fi

# --- access key ---------------------------------------------------------
if [ ! -f "$ENV_FILE" ]; then
  KEY_OUT="$("$GARAGE" -c "$CONF" key create "$KEY_NAME")"
  AK="$(printf '%s\n' "$KEY_OUT" | grep -i 'key id' | awk '{print $NF}' | head -1)"
  SK="$(printf '%s\n' "$KEY_OUT" | grep -i 'secret key' | awk '{print $NF}' | head -1)"
  if [ -z "$AK" ] || [ -z "$SK" ]; then
    say "FATAL: could not parse key output"
    printf '%s\n' "$KEY_OUT"
    exit 1
  fi
  umask 077
  cat >"$ENV_FILE" <<EOF
# DEV proctoring media store (Garage). Root-only. In the API environment point
# S3_ENDPOINT_URL at the public host that browsers can reach, not at loopback.
S3_ENDPOINT_URL=http://127.0.0.1:$S3_PORT
S3_REGION=$S3_REGION
S3_BUCKET=$BUCKET
S3_ACCESS_KEY_ID=$AK
S3_SECRET_ACCESS_KEY=$SK
S3_FORCE_PATH_STYLE=true
S3_PRESIGN_TTL_SECONDS=900
EOF
  chmod 0600 "$ENV_FILE"
fi

set -a
# shellcheck disable=SC1090
. "$ENV_FILE"
set +a

# --- bucket and permissions --------------------------------------------
"$GARAGE" -c "$CONF" bucket create "$BUCKET" 2>&1 | tail -2 || true
# Owner is needed for bucket-level calls (CORS, lifecycle); the application
# itself only exercises object read/write.
"$GARAGE" -c "$CONF" bucket allow --owner "$BUCKET" --key "$KEY_NAME" 2>&1 | tail -3 || true
"$GARAGE" -c "$CONF" bucket info "$BUCKET" 2>&1 | sed -n '1,8p' || true

# --- bucket-level configuration ----------------------------------------
# Written with signed requests: the AIStor `mc` client cannot parse Garage's
# empty responses for PutBucketCors and ListBucketLifecycle, so it neither sets
# CORS nor notices an existing lifecycle rule.
ORIGINS="$ALLOWED_ORIGINS" TRIAL_DAYS="$TRIAL_PREFIX_TTL_DAYS" python3 - <<'PY'
import hashlib
import hmac
import os
import urllib.error
import urllib.request
from datetime import UTC, datetime

endpoint = os.environ["S3_ENDPOINT_URL"].rstrip("/")
bucket = os.environ["S3_BUCKET"]
ak = os.environ["S3_ACCESS_KEY_ID"]
sk = os.environ["S3_SECRET_ACCESS_KEY"]
region = os.environ.get("S3_REGION", "us-east-1")
origins = os.environ["ORIGINS"].split()
trial_days = os.environ.get("TRIAL_DAYS", "1")
NS = "http://s3.amazonaws.com/doc/2006-03-01/"


def signed(method: str, query: str, body: bytes = b"") -> tuple[int, str]:
    now = datetime.now(UTC)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")
    payload_hash = hashlib.sha256(body).hexdigest()
    host = endpoint.split("://", 1)[1]
    path = f"/{bucket}/"
    canonical_headers = (
        f"host:{host}\n"
        f"x-amz-content-sha256:{payload_hash}\n"
        f"x-amz-date:{amz_date}\n"
    )
    signed_headers = "host;x-amz-content-sha256;x-amz-date"
    canonical_request = "\n".join(
        [method, path, query, canonical_headers, signed_headers, payload_hash]
    )
    scope = f"{date_stamp}/{region}/s3/aws4_request"
    string_to_sign = "\n".join(
        [
            "AWS4-HMAC-SHA256",
            amz_date,
            scope,
            hashlib.sha256(canonical_request.encode()).hexdigest(),
        ]
    )
    key = ("AWS4" + sk).encode()
    for part in (date_stamp, region, "s3", "aws4_request"):
        key = hmac.new(key, part.encode(), hashlib.sha256).digest()
    signature = hmac.new(key, string_to_sign.encode(), hashlib.sha256).hexdigest()
    request = urllib.request.Request(
        f"{endpoint}{path}?{query}",
        data=body or None,
        method=method,
        headers={
            "Host": host,
            "x-amz-date": amz_date,
            "x-amz-content-sha256": payload_hash,
            "Authorization": (
                f"AWS4-HMAC-SHA256 Credential={ak}/{scope}, "
                f"SignedHeaders={signed_headers}, Signature={signature}"
            ),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, response.read().decode(errors="replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode(errors="replace")


lifecycle = (
    f'<LifecycleConfiguration xmlns="{NS}"><Rule>'
    "<ID>prep-expiry</ID>"
    "<Filter><Prefix>prep/</Prefix></Filter>"
    "<Status>Enabled</Status>"
    f"<Expiration><Days>{trial_days}</Days></Expiration>"
    "</Rule></LifecycleConfiguration>"
)
status, current = signed("GET", "lifecycle=")
if status < 300 and current.count("<Prefix>prep/</Prefix>") == 1:
    print("lifecycle: prep/ expiry already present")
else:
    status, response = signed("PUT", "lifecycle=", lifecycle.encode())
    detail = "" if status < 300 else f" {response[:200]}"
    print(f"lifecycle: {'set' if status < 300 else 'FAILED'} ({status}){detail}")

cors = (
    f'<CORSConfiguration xmlns="{NS}"><CORSRule>'
    + "".join(f"<AllowedOrigin>{origin}</AllowedOrigin>" for origin in origins)
    + "<AllowedMethod>GET</AllowedMethod><AllowedMethod>PUT</AllowedMethod>"
    "<AllowedMethod>HEAD</AllowedMethod><AllowedHeader>*</AllowedHeader>"
    "<ExposeHeader>ETag</ExposeHeader><MaxAgeSeconds>3000</MaxAgeSeconds>"
    "</CORSRule></CORSConfiguration>"
)
status, response = signed("PUT", "cors=", cors.encode())
detail = "" if status < 300 else f" {response[:200]}"
print(f"cors: {'set' if status < 300 else 'FAILED'} ({status}){detail}")
PY

# --- smoke test ---------------------------------------------------------
export MC_HOST_local="http://${S3_ACCESS_KEY_ID}:${S3_SECRET_ACCESS_KEY}@127.0.0.1:${S3_PORT}"
printf 'kamilya-probe\n' >/tmp/kml-probe.txt
"$MC" cp /tmp/kml-probe.txt "local/$BUCKET/_probe.txt" >/dev/null 2>&1 && say "put: ok" || say "put: FAILED"
SHARE_URL="$("$MC" share download --expire 5m "local/$BUCKET/_probe.txt" 2>/dev/null | tail -1 | sed -e 's/^Share: //')"
if [ -n "$SHARE_URL" ] && wget -q -O - "$SHARE_URL" | grep -q kamilya-probe; then
  say "presigned GET: ok"
else
  say "presigned GET: FAILED"
fi
"$MC" rm "local/$BUCKET/_probe.txt" >/dev/null 2>&1 || true

say "--- state ---"
"$GARAGE" -c "$CONF" status 2>&1 | sed -n '1,12p' || true
say "credentials: $ENV_FILE (0600)"
say "access key id: $S3_ACCESS_KEY_ID"
say "healthcheck: http://127.0.0.1:3903/health"
say "next: run scripts/dev/check_media_storage_live.py against this endpoint"
