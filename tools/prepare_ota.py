"""Stage a signed Olimex application outside Git. No signing or publishing."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

BOARD = "olimex-esp32-poe-iso-ea-ind-rev-o"
ROOT = b"https://raw.githubusercontent.com/Heddan76/Tesla-BLE-ESP32-Gateway/main/ota/olimex-rev-o/"
APP = "olimex-rev-o.bin"


def metadata(data, channel):
    # ESP32 image header (24), first segment header (8), esp_app_desc_t.
    if not 8192 <= len(data) <= 0x1F0000 or len(data) % 4096:
        raise ValueError("invalid signed image size")
    if data[0] != 0xE9 or data[12:14] != bytes(2) or data[32:36] != bytes.fromhex("3254cdab"):
        raise ValueError("expected classic ESP32 application")
    if data[80:112].split(b"\0")[0] != b"tesla-key-esp32":
        raise ValueError("wrong project")
    version = data[48:80].split(b"\0")[0].decode("ascii")
    number = r"(?:0|[1-9][0-9]*)"
    pattern = r"\.".join([number] * 3) + (r"-dev\." + number if channel == "dev" else "")
    if len(version) > 31 or not re.fullmatch(pattern, version):
        raise ValueError("version does not match channel")
    elf = data[176:208]
    if elf in (bytes(32), b"\xff" * 32):
        raise ValueError("invalid ELF identity")
    for folder in (b"dev/", b"release/"):
        for name in (b"manifest.json", APP.encode()):
            if ROOT + folder + name + b"\0" not in data:
                raise ValueError("missing Olimex OTA endpoint")
    part = dict(path=APP, offset=0x20000, size=len(data),
                sha256=hashlib.sha256(data).hexdigest(), elf_sha256=elf.hex())
    return dict(board=BOARD, version=version, builds=[dict(parts=[part])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("channel", choices=["release", "dev"])
    parser.add_argument("signed_app", type=Path)
    parser.add_argument("public_key", type=Path)
    parser.add_argument("notes", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not args.public_key.read_bytes().startswith(b"-----BEGIN PUBLIC KEY-----"):
        parser.error("use the trusted public PEM key only")
    output = args.output.resolve()
    if output.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error("stage outside the repository")
    data = args.signed_app.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        app = Path(tmp) / APP
        app.write_bytes(data)
        subprocess.run(["espsecure", "verify-signature", "--version", "2",
                        "--keyfile", str(args.public_key.resolve()), str(app)], check=True)
    manifest = metadata(data, args.channel)
    notes = args.notes.read_text(encoding="utf-8").strip()
    if not notes or len(notes.encode()) > 1024:
        parser.error("expected 1–1024 bytes of release notes")
    output.mkdir(parents=True, exist_ok=False)
    (output / APP).write_bytes(data)
    for name, obj in [("manifest", manifest),
                      ("changelog", dict(version=manifest["version"], changelog=notes))]:
        (output / (name + ".json")).write_text(
            json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
