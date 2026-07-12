#!/usr/bin/env python3
"""Validate an explicit, registered Obsidian vault before knowledge work."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from obsidian_cli import ObsidianCliError, app_is_running, resolve_vault, run


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault-path", required=True)
    parser.add_argument("--require-scope", default="Knowledge")
    ns = parser.parse_args()

    path = Path(ns.vault_path).expanduser().resolve()
    if not app_is_running():
        raise ObsidianCliError("Obsidian desktop app is not running")
    vault = resolve_vault(path)
    scope = path / ns.require_scope
    result: dict[str, object] = {
        "ok": True,
        "vault": {"name": vault.name, "path": str(vault.path)},
        "obsidian_running": True,
        "scope": {"path": str(scope), "exists": scope.is_dir()},
    }
    version = subprocess.run(["obsidian", "version"], capture_output=True, text=True)
    result["cli_version"] = version.stdout.strip()
    try:
        result["files"] = int(run(vault, "vault", ["info=files"]).strip())
        result["folders"] = int(run(vault, "vault", ["info=folders"]).strip())
        result["sync_status"] = run(vault, "sync:status").strip()
    except (ValueError, ObsidianCliError) as exc:
        result["warnings"] = [f"Could not collect optional vault diagnostics: {exc}"]
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ObsidianCliError as exc:
        print(f"vault preflight failed: {exc}")
        raise SystemExit(2)
