#!/usr/bin/env python3
"""Convert a tellmesh-passwords handoff into lockerless `import` records.

`tellmesh-passwords handoff <entry_id> --origin … --path out.json` writes an AES-256-GCM envelope
(version 1, algorithm aes-256-gcm, base64url iv/tag/ciphertext, no AAD) and prints a one-time key.
The plaintext payload is:

    {"schema":"tellmesh.password-handoff/v1","kind":"personal-password",
     "destination":"<uuid>","id":"<uuid>","origin":"https://host","login":"…","password":"…"}

This script decrypts it with that key and prints the record shape `lockerless import` accepts, so the
migration is `tellmesh-passwords handoff … | convert | lockerless import --file -`.

    ./tellmesh_to_lockerless.py handoff.json --key '<one-time key>'
    ./tellmesh_to_lockerless.py handoff.json --key … --ndjson     # one record per line
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import pathlib
import sys
import urllib.parse

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:  # pragma: no cover
    raise SystemExit("pip install cryptography")


def unb64(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def decrypt(envelope: dict, key: str) -> dict:
    if envelope.get("version") != 1 or envelope.get("algorithm") != "aes-256-gcm":
        raise SystemExit("unsupported handoff envelope (expected version 1 / aes-256-gcm)")
    cipher = AESGCM(hashlib.sha256(key.encode()).digest())
    sealed = unb64(envelope["ciphertext"]) + unb64(envelope["tag"])
    payload = cipher.decrypt(unb64(envelope["iv"]), sealed, None)
    data = json.loads(payload)
    if data.get("schema") != "tellmesh.password-handoff/v1" or data.get("kind") != "personal-password":
        raise SystemExit("not a tellmesh.password-handoff/v1 personal-password payload")
    return data


def record(payload: dict) -> dict:
    url = urllib.parse.urlsplit(payload["origin"])
    if url.scheme != "https" or not url.hostname:
        raise SystemExit(f"origin is not https: {payload['origin']!r}")
    host = url.hostname.lower()
    if url.port and url.port != 443:
        host = f"{host}:{url.port}"
    out = {"provider": "tellmesh-passwords", "host": host, "password": payload["password"]}
    login = str(payload.get("login") or "")
    if login:
        out["username"] = login
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=pathlib.Path, help="handoff envelope written by tellmesh-passwords")
    parser.add_argument("--key", required=True, help="one-time key printed by the handoff command")
    parser.add_argument("--ndjson", action="store_true", help="print newline-delimited JSON instead of an array")
    args = parser.parse_args()

    payload = decrypt(json.loads(args.handoff.read_text(encoding="utf-8")), args.key)
    converted = record(payload)
    if args.ndjson:
        print(json.dumps(converted, ensure_ascii=False))
    else:
        print(json.dumps([converted], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
