#!/usr/bin/env python3
"""Concatenate chunked feed parts into the stable public catalogue files."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "parts-manifest.json"


def main() -> int:
    if not MANIFEST.is_file():
        print("No parts-manifest.json yet; nothing to assemble.")
        return 0
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = manifest.get("files") or {}
    if not files:
        print("Manifest has no files.")
        return 0
    for dest_name, info in files.items():
        part_names = list((info or {}).get("parts") or [])
        expected = (info or {}).get("sha256")
        expected_bytes = (info or {}).get("bytes")
        if not part_names or not expected:
            print(dest_name + ": incomplete manifest, skipping.")
            return 0
        chunks = []
        for rel in part_names:
            path = ROOT / rel
            if not path.is_file():
                print(dest_name + ": missing " + rel + "; waiting for remaining parts.")
                return 0
            chunks.append(path.read_bytes())
        data = b"".join(chunks)
        digest = hashlib.sha256(data).hexdigest()
        if digest != expected or (expected_bytes is not None and len(data) != expected_bytes):
            print(dest_name + ": parts do not match manifest checksum yet.")
            return 0
        (ROOT / dest_name).write_bytes(data)
        print("Wrote " + dest_name + " (" + str(len(data)) + " bytes, sha256=" + digest + ")")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
