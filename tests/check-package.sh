#!/bin/sh
# Synthetic data only. No flashable firmware or production keys.
set -eu
umask 077
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out "$tmp/test.pem" 2>/dev/null
openssl pkey -in "$tmp/test.pem" -pubout -out "$tmp/public.pem"
python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
out = Path(sys.argv[1])
blob = bytearray(4096)
blob[0] = 0xe9
blob[32:36] = bytes.fromhex("3254cdab")
blob[48:54] = b"1.6.17"
blob[80:95] = b"tesla-key-esp32"
blob[176:208] = bytes(range(32))
for channel in ("release", "dev"):
    for file in ("manifest.json", "olimex-rev-o.bin"):
        blob.extend(f"https://raw.githubusercontent.com/Heddan76/Tesla-BLE-ESP32-Gateway/main/ota/olimex-rev-o/{channel}/{file}\0".encode())
(out / "test.bin").write_bytes(blob)
(out / "notes").write_text("Test")
PY
espsecure sign-data --version 2 --keyfile "$tmp/test.pem" --output "$tmp/signed.bin" "$tmp/test.bin"
stage() {
    python3 tools/prepare_ota.py "$1" "$tmp/signed.bin" "$tmp/public.pem" "$tmp/notes" "$tmp/$2"
}
stage release ok
cmp "$tmp/signed.bin" "$tmp/ok/olimex-rev-o.bin"
test -s "$tmp/ok/manifest.json" && test -s "$tmp/ok/changelog.json"
if stage dev wrong-channel >/dev/null 2>&1; then exit 1; fi
printf x | dd of="$tmp/signed.bin" bs=1 seek=512 conv=notrunc 2>/dev/null
if stage release corrupt >/dev/null 2>&1; then exit 1; fi
test ! -e "$tmp/corrupt"
echo 'Signed package, channel mismatch and corrupted image checks passed'
