"""Restore a committed gzip+base64 Python source archive."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Path to the .py.gz.b64 text source")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--sha256",
        default="f4913474755a239cc3ced9732233ec330fb8af8b749f9b89aa7316547bfbe92c",
    )
    args = parser.parse_args()
    try:
        compressed = base64.b64decode(args.source.read_text(encoding="ascii"), validate=True)
        source = gzip.decompress(compressed)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Could not restore source archive: {exc}") from exc
    actual = hashlib.sha256(source).hexdigest()
    if actual != args.sha256:
        raise SystemExit(f"SHA-256 mismatch: expected {args.sha256}, got {actual}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(source)
    print(f"Restored {args.output} ({len(source)} bytes; SHA-256 {actual})")


if __name__ == "__main__":
    main()
