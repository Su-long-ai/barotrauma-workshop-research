import csv
import os
import tempfile
import unittest
from pathlib import Path

import scripts.validate_registry_evidence_paths as gate


class RegistryEvidencePathTests(unittest.TestCase):
    def write_registry(self, root: Path, evidence: str):
        path = root / "registry.csv"
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["RegistryId", "Title", "LocalizationEvidence", "Evidence", "Source"])
            w.writeheader()
            w.writerow({
                "RegistryId": "test:1",
                "Title": "Test",
                "LocalizationEvidence": "",
                "Evidence": evidence,
                "Source": "",
            })
        return path

    def test_existing_unqualified_path_passes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "docs").mkdir()
            (root / "docs" / "ok.md").write_text("ok", encoding="utf-8")
            reg = self.write_registry(root, "docs/ok.md")
            old = Path.cwd()
            os.chdir(root)
            try:
                self.assertEqual(gate.find_missing(reg), [])
            finally:
                os.chdir(old)

    def test_missing_unqualified_path_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            reg = self.write_registry(root, "docs/missing.md")
            old = Path.cwd()
            os.chdir(root)
            try:
                missing = gate.find_missing(reg)
                self.assertEqual(len(missing), 1)
                self.assertEqual(missing[0][3], "docs/missing.md")
            finally:
                os.chdir(old)

    def test_branch_qualified_and_actions_refs_are_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            reg = self.write_registry(
                root,
                "agent/old-branch:docs/missing.md;localization/closure:projects/missing.json;Actions:12345",
            )
            old = Path.cwd()
            os.chdir(root)
            try:
                self.assertEqual(gate.find_missing(reg), [])
            finally:
                os.chdir(old)

    def test_path_at_branch_refs_are_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            reg = self.write_registry(
                root,
                ".github/workflows/g6.yml@governance/g6-b0-d15-run-2026-12-09;"
                "scripts/probe.py@feature-branch",
            )
            old = Path.cwd()
            os.chdir(root)
            try:
                self.assertEqual(gate.find_missing(reg), [])
            finally:
                os.chdir(old)

    def test_path_at_sha_still_checks_current_path(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "docs").mkdir()
            (root / "docs" / "ok.md").write_text("ok", encoding="utf-8")
            reg = self.write_registry(root, "docs/ok.md@abcdef1")
            old = Path.cwd()
            os.chdir(root)
            try:
                self.assertEqual(gate.find_missing(reg), [])
            finally:
                os.chdir(old)


if __name__ == "__main__":
    unittest.main()
