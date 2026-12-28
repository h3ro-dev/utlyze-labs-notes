#!/usr/bin/env python3
"""Unit and negative-path tests for verify.py (Python stdlib unittest)."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import verify

REPO_ROOT = Path(__file__).resolve().parent.parent


class VerifyRepoTests(unittest.TestCase):
    def test_full_repo_offline_passes(self) -> None:
        receipt = verify.verify_repo(REPO_ROOT, require_node=True)
        self.assertTrue(receipt["ok"], msg=f"errors={receipt['errors']}")
        self.assertEqual(receipt["summary"]["error_count"], 0)
        self.assertEqual(receipt["summary"]["hygiene_findings"], 0)
        self.assertEqual(receipt["summary"]["entries_checked"], 21)
        self.assertEqual(receipt["summary"]["checksum_manifests_checked"], 10)
        self.assertGreaterEqual(receipt["summary"]["unique_files_hashed"], 185)
        self.assertGreaterEqual(receipt["summary"]["claims_passed"], 22)

    def test_single_slug_fast_path(self) -> None:
        receipt = verify.verify_repo(REPO_ROOT, slugs=["agent-queue"])
        self.assertTrue(receipt["ok"], msg=f"errors={receipt['errors']}")
        self.assertEqual(receipt["summary"]["entries_checked"], 1)
        self.assertEqual(receipt["summary"]["unique_scripts_executed"], 1)

    def _copy_minimal_repo(self, tmp: Path) -> Path:
        root = tmp / "repo"
        (root / "notes").mkdir(parents=True)
        (root / "data" / "2026-12-26-agent-queue").mkdir(parents=True)
        shutil.copy2(REPO_ROOT / "notes" / "agent-queue.md", root / "notes" / "agent-queue.md")
        for f in (REPO_ROOT / "data" / "2026-12-26-agent-queue").iterdir():
            if f.is_file():
                shutil.copy2(f, root / "data" / "2026-12-26-agent-queue" / f.name)
        full_manifest = json.loads((REPO_ROOT / "evidence.json").read_text(encoding="utf-8"))
        entry = next(e for e in full_manifest["entries"] if e["slug"] == "agent-queue")
        mini = dict(full_manifest, entries=[entry])
        (root / "evidence.json").write_text(json.dumps(mini, indent=2), encoding="utf-8")
        return root

    def test_detects_sha256_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._copy_minimal_repo(Path(td))
            obs = root / "data" / "2026-12-26-agent-queue" / "observations.json"
            obs.write_text(obs.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            receipt = verify.verify_repo(root)
            self.assertFalse(receipt["ok"])
            self.assertTrue(any("SHA-256 mismatch" in e for e in receipt["errors"]), receipt["errors"])

    def test_detects_prose_claim_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._copy_minimal_repo(Path(td))
            note = root / "notes" / "agent-queue.md"
            note.write_text(note.read_text(encoding="utf-8").replace("16,093", "99,999"), encoding="utf-8")
            receipt = verify.verify_repo(root)
            self.assertFalse(receipt["ok"])
            self.assertTrue(any("claim agent-queue.fleet-totals" in e for e in receipt["errors"]), receipt["errors"])

    def test_detects_unregistered_note(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._copy_minimal_repo(Path(td))
            (root / "notes" / "orphan-story.md").write_text("# Orphan\n", encoding="utf-8")
            receipt = verify.verify_repo(root)
            self.assertFalse(receipt["ok"])
            self.assertTrue(any("unregistered note" in e for e in receipt["errors"]), receipt["errors"])

    def test_detects_private_path_leak(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._copy_minimal_repo(Path(td))
            note = root / "notes" / "agent-queue.md"
            note.write_text(note.read_text(encoding="utf-8") + "\nSource: /Users/alice/private/raw.csv\n", encoding="utf-8")
            receipt = verify.verify_repo(root)
            self.assertFalse(receipt["ok"])
            self.assertEqual(receipt["summary"]["hygiene_findings"], 1)
            self.assertTrue(any("macos_user_path" in e for e in receipt["errors"]), receipt["errors"])

    def test_scaffold_generates_valid_packet_and_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            entry = verify.scaffold_packet(
                root,
                "next-study",
                title="Next Utlyze Labs Study",
                date_str="2026-12-31",
                data_dir="data/2026-12-31-next-study",
                write=True,
            )
            self.assertEqual(entry["slug"], "next-study")
            self.assertEqual(entry["canonical_url"], "https://www.utlyze.com/notes/next-study")
            self.assertTrue((root / "data/2026-12-31-next-study/check.py").is_file())
            self.assertTrue((root / "data/2026-12-31-next-study/README.md").is_file())


if __name__ == "__main__":
    unittest.main()
