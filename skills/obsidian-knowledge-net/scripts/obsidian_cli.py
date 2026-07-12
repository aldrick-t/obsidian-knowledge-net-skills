#!/usr/bin/env python3
"""Small, dependency-free wrapper around the Obsidian CLI."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


class ObsidianCliError(RuntimeError):
    pass


@dataclass(frozen=True)
class Vault:
    name: str
    path: Path


def _obsidian_binary() -> str:
    binary = shutil.which("obsidian")
    if not binary:
        raise ObsidianCliError("Obsidian CLI is not available on PATH")
    return binary


def app_is_running() -> bool:
    if sys.platform == "darwin":
        result = subprocess.run(["pgrep", "-x", "Obsidian"], capture_output=True, text=True)
    else:
        result = subprocess.run(["pgrep", "-f", "[Oo]bsidian"], capture_output=True, text=True)
    if result.returncode == 0:
        return True
    if result.returncode == 1:
        return False
    # Some managed sandboxes deny process inspection while still allowing the
    # registered CLI to connect to the running desktop instance.
    probe = subprocess.run(
        [_obsidian_binary(), "vaults"],
        capture_output=True,
        text=True,
        timeout=5,
    )
    return probe.returncode == 0 and bool(probe.stdout.strip())


def _run_raw(args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run([_obsidian_binary(), *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"
        raise ObsidianCliError(message)
    return result


def registered_vaults() -> list[Vault]:
    result = _run_raw(["vaults", "verbose"])
    vaults: list[Vault] = []
    for line in result.stdout.splitlines():
        if not line.strip() or "\t" not in line:
            continue
        name, path = line.split("\t", 1)
        vaults.append(Vault(name.strip(), Path(path.strip()).expanduser().resolve()))
    return vaults


def resolve_vault(vault_path: str | os.PathLike[str]) -> Vault:
    requested = Path(vault_path).expanduser().resolve()
    vaults = registered_vaults()
    matches = [vault for vault in vaults if vault.path == requested]
    if len(matches) != 1:
        known = "\n".join(f"- {v.name}: {v.path}" for v in vaults) or "(none)"
        raise ObsidianCliError(f"Vault path is not uniquely registered: {requested}\nKnown vaults:\n{known}")
    return matches[0]


def encode_cli_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("\n", "\\n").replace("\t", "\\t")


def run(vault: Vault, command: str, args: Iterable[str] = ()) -> str:
    result = _run_raw([f"vault={vault.name}", command, *args])
    return result.stdout


def read(vault: Vault, path: str) -> str:
    return run(vault, "read", [f"path={path}"])


def create(vault: Vault, path: str, content: str, *, overwrite: bool = False) -> str:
    args = [f"path={path}", f"content={encode_cli_text(content)}", "silent"]
    if overwrite:
        args.append("overwrite")
    return run(vault, "create", args)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault-path", required=True)
    parser.add_argument("command", choices=["files", "read", "search", "unresolved", "orphans", "deadends"])
    parser.add_argument("args", nargs="*")
    ns = parser.parse_args()

    if not app_is_running():
        raise ObsidianCliError("Obsidian desktop app is not running")
    vault = resolve_vault(ns.vault_path)
    sys.stdout.write(run(vault, ns.command, ns.args))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ObsidianCliError as exc:
        print(f"obsidian-knowledge-net: {exc}", file=sys.stderr)
        raise SystemExit(2)
