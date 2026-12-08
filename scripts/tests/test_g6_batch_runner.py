import importlib.util
import json
import pathlib
import subprocess
import tempfile
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "run_g6_profile_vessel_batch",
    ROOT / "scripts" / "run_g6_profile_vessel_batch.py",
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class TestG6BatchRunner(unittest.TestCase):
    def test_subprocess_timeout_becomes_recordable_result(self):
        exc = subprocess.TimeoutExpired(
            cmd=["synthetic"], timeout=5, output="partial-out", stderr="partial-err"
        )
        with mock.patch.object(MOD.subprocess, "run", side_effect=exc):
            result = MOD.run(["synthetic"], timeout=5)
        self.assertEqual(result["returncode"], 124)
        self.assertTrue(result["timed_out"])
        self.assertEqual(result["timeout_seconds"], 5)
        self.assertIn("partial-out", result["stdout_tail"])
        self.assertIn("partial-err", result["stderr_tail"])

    def test_isolated_server_clone_does_not_mutate_template(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            template = td / "template"
            template.mkdir()
            (template / "config_player.xml").write_text("template", encoding="utf-8")
            (template / "LocalMods").mkdir()
            (template / "LocalMods" / "marker.txt").write_text("immutable", encoding="utf-8")
            parent, clone = MOD.clone_server_root(template, "SYNTHETIC")
            try:
                self.assertEqual(
                    (clone / "config_player.xml").read_text(encoding="utf-8"),
                    "template",
                )
                (clone / "config_player.xml").write_text("mutated", encoding="utf-8")
                (clone / "LocalMods" / "marker.txt").write_text("changed", encoding="utf-8")
                self.assertEqual(
                    (template / "config_player.xml").read_text(encoding="utf-8"),
                    "template",
                )
                self.assertEqual(
                    (template / "LocalMods" / "marker.txt").read_text(encoding="utf-8"),
                    "immutable",
                )
            finally:
                import shutil
                shutil.rmtree(parent, ignore_errors=True)

    def test_partial_snapshot_is_fail_closed_until_all_records_exist(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            batch = td / "batch.json"
            identity = td / "identity.json"
            out = td / "out"
            out.mkdir()
            batch.write_text('{"schema":"qyz.g6.vessel-batch.v1"}\n', encoding="utf-8")
            identity.write_text('{"identity":"synthetic"}\n', encoding="utf-8")
            args = types.SimpleNamespace(
                batch=batch,
                identity=identity,
                out=out,
                campaign_seed="seed",
                game_version="1.15.34.1",
                source_commit="deadbeef",
            )
            manifest = {
                "vessels": [
                    {"key": "A", "submarine": "A", "vessel_workshop_id": "1"},
                    {"key": "B", "submarine": "B", "vessel_workshop_id": "2"},
                ]
            }
            first = [{"key": "A", "pass": True}]
            partial = MOD.write_snapshot(args, manifest, first, complete=False)
            self.assertFalse(partial["complete"])
            self.assertFalse(partial["pass"])
            self.assertEqual(partial["expected_total"], 2)
            self.assertEqual(partial["completed_records"], 1)
            on_disk = json.loads((out / "BATCH_RESULT.json").read_text(encoding="utf-8"))
            self.assertFalse(on_disk["pass"])
            self.assertFalse((out / "BATCH_RESULT.json.tmp").exists())

            final = MOD.write_snapshot(
                args, manifest, first + [{"key": "B", "pass": True}], complete=True
            )
            self.assertTrue(final["complete"])
            self.assertTrue(final["pass"])
            self.assertEqual(final["passed"], 2)
            self.assertEqual(final["failed"], 0)


if __name__ == "__main__":
    unittest.main()
