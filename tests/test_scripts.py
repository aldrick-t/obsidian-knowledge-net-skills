import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "obsidian-knowledge-net"
AUDIT = SKILL / "scripts" / "link_audit.py"
CONFLICT = SKILL / "scripts" / "conflict_check.py"


def write_note(path: Path, note_id: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\n"
        f"id: {note_id}\n"
        "type: event\n"
        "status: provisional\n"
        "confidence: medium\n"
        "title: Test note\n"
        "created: 2026-07-12\n"
        "updated: 2026-07-12\n"
        "---\n\n"
        f"{body}\n",
        encoding="utf-8",
    )


class ScriptTests(unittest.TestCase):
    def test_link_audit_clean_namespace(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = Path(directory)
            write_note(vault / "Knowledge/Indexes/Hub.md", "kn-hub", "[[Knowledge/Events/Incident]]")
            write_note(vault / "Knowledge/Events/Incident.md", "kn-incident", "[[Knowledge/Indexes/Hub]]")
            result = subprocess.run(
                [sys.executable, str(AUDIT), "--vault-path", str(vault), "--scope", "Knowledge"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(json.loads(result.stdout)["ok"])

    def test_link_audit_reports_duplicate_and_missing_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            vault = Path(directory)
            write_note(vault / "Knowledge/Indexes/Hub.md", "kn-duplicate", "[[Knowledge/Missing]]")
            write_note(vault / "Knowledge/Events/Incident.md", "kn-duplicate", "")
            result = subprocess.run(
                [sys.executable, str(AUDIT), "--vault-path", str(vault), "--scope", "Knowledge"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 3)
            report = json.loads(result.stdout)
            self.assertIn("kn-duplicate", report["duplicate_ids"])
            self.assertEqual(len(report["missing_links"]), 1)

    def test_conflict_check_matches_and_rejects_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "note.md"
            path.write_text("first\n", encoding="utf-8")
            initial = subprocess.run(
                [sys.executable, str(CONFLICT), "--file", str(path)],
                capture_output=True,
                text=True,
                check=True,
            )
            digest = json.loads(initial.stdout)["sha256"]
            matching = subprocess.run(
                [sys.executable, str(CONFLICT), "--file", str(path), "--expected-sha256", digest],
                capture_output=True,
                text=True,
            )
            self.assertEqual(matching.returncode, 0)
            path.write_text("changed\n", encoding="utf-8")
            mismatch = subprocess.run(
                [sys.executable, str(CONFLICT), "--file", str(path), "--expected-sha256", digest],
                capture_output=True,
                text=True,
            )
            self.assertEqual(mismatch.returncode, 3)


if __name__ == "__main__":
    unittest.main()
