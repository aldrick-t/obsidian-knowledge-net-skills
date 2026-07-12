#!/usr/bin/env python3
"""Hash a file and enforce an optimistic-concurrency precondition."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--expected-sha256")
    ns = parser.parse_args()
    path = Path(ns.file).expanduser().resolve()
    current = sha256(path)
    matches = None if not ns.expected_sha256 else current == ns.expected_sha256
    print(json.dumps({"file": str(path), "sha256": current, "matches": matches}, indent=2))
    return 0 if matches is not False else 3


if __name__ == "__main__":
    raise SystemExit(main())
