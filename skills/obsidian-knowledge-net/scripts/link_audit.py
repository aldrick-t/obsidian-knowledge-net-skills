#!/usr/bin/env python3
"""Audit Knowledge Markdown notes without third-party dependencies."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

WIKILINK = re.compile(r"(?<!!)\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)


def parse_frontmatter(text: str) -> dict[str, str | list[str]] | None:
    match = FRONTMATTER.search(text)
    if not match:
        return None
    values: dict[str, str | list[str]] = {}
    current_list: str | None = None
    for raw in match.group(1).splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("  - ") and current_list:
            existing = values.setdefault(current_list, [])
            if isinstance(existing, list):
                existing.append(line[4:].strip())
            continue
        current_list = None
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        if not value:
            values[key] = []
            current_list = key
        else:
            values[key] = value
    return values


def note_type(metadata: object) -> object:
    return metadata.get("type") if isinstance(metadata, dict) else None


def audit(vault: Path, scope: str) -> dict:
    root = vault / scope
    files = sorted(root.rglob("*.md")) if root.is_dir() else []
    by_id: defaultdict[str, list[str]] = defaultdict(list)
    notes: dict[str, dict[str, object]] = {}
    targets: dict[str, Path] = {}
    aliases: dict[str, Path] = {}
    for path in files:
        relative = path.relative_to(vault).as_posix()
        text = path.read_text(encoding="utf-8")
        metadata = parse_frontmatter(text)
        record: dict[str, object] = {"metadata": metadata, "links": []}
        notes[relative] = record
        if metadata is None:
            record["error"] = "missing-frontmatter"
        else:
            note_id = metadata.get("id")
            if isinstance(note_id, str) and note_id:
                by_id[note_id].append(relative)
            elif note_type(metadata) != "index":
                record["error"] = "missing-id"
            alias_value = metadata.get("aliases", [])
            if isinstance(alias_value, str):
                alias_value = [alias_value]
            if isinstance(alias_value, list):
                for alias in alias_value:
                    if isinstance(alias, str):
                        aliases[alias] = path
        targets[path.stem] = path
        targets[relative.removesuffix(".md")] = path

    missing: list[dict[str, str]] = []
    incoming: defaultdict[str, int] = defaultdict(int)
    for relative, record in notes.items():
        text = (vault / relative).read_text(encoding="utf-8")
        links = [match.group(1).strip() for match in WIKILINK.finditer(text)]
        record["links"] = links
        for target in links:
            destination = targets.get(target) or aliases.get(target)
            if destination is None:
                missing.append({"source": relative, "target": target})
            else:
                incoming[destination.relative_to(vault).as_posix()] += 1

    duplicate_ids = {key: value for key, value in by_id.items() if len(value) > 1}
    orphaned = [
        relative
        for relative in notes
        if incoming[relative] == 0 and note_type(notes[relative].get("metadata")) != "index"
    ]
    metadata_errors = {
        path: record["error"] for path, record in notes.items() if "error" in record
    }
    return {
        "scope": scope,
        "files": len(files),
        "duplicate_ids": duplicate_ids,
        "missing_links": missing,
        "metadata_errors": metadata_errors,
        "orphaned_notes": sorted(orphaned),
        "ok": not duplicate_ids and not missing and not metadata_errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault-path", required=True)
    parser.add_argument("--scope", default="Knowledge")
    ns = parser.parse_args()
    report = audit(Path(ns.vault_path).expanduser().resolve(), ns.scope)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
