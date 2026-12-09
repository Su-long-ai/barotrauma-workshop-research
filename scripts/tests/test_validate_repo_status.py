import hashlib
import io
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_repo_status import Repository, read_zip_profiles, semantic_hash, verify_exact_profiles


class FixtureRepo:
    def __init__(self):
        self.files = {}
        self.project = {"game_version": "fixture-only"}
        self.release = {
            "game_version": "fixture-release",
            "zip_path": "release/fixture.zip", "summary_path": "release/summary.json",
            "exact_profiles": {}, "profile_entry_breakdown": dict(vanilla=1, workshop=1, local_support=0),
            "main_entries": 2, "fleet_ships_in_main": 1, "main_workshop_count": 1,
            "main_local_support_count": 0, "vanilla_entry_count": 1,
            "exact_zip_client_acceptance": "PENDING",
        }
        summary = {"game_version": self.release["game_version"], "main_entries": 2}
        self.zipped = []
        for role, local in (("MAIN", 0), ("FLEET_8", 1)):
            body = '<mods name="' + role + '">\n  <Vanilla />\n  <Workshop id="123" />\n'
            if local:
                body += '  <Local name="test" />\n'
            body = (body + "</mods>\n").encode()
            git_path = f"release/profiles/{role}.xml"
            report_path = f"evidence/{role}.json"
            self.files[git_path] = body
            windows = body.replace(b"\n", b"\r\n")
            self.zipped.append(("profiles\\" + role + ".xml", windows))
            runtime = {
                "windows_dedicated_server": "NOT_RUN_FOR_THIS_EXACT_PROFILE",
                "true_round_start": "NOT_RUN_FOR_THIS_EXACT_PROFILE",
                "windows_client_visual_and_campaign": "PENDING_LOCAL",
            }
            profile = {
                "report_path": report_path, "profile_path": git_path,
                "file_sha256": hashlib.sha256(windows).hexdigest(),
                "semantic_sha256": semantic_hash(ET.fromstring(body)), "entries": 2 + local,
                "entry_breakdown": dict(vanilla=1, workshop=1, local_support=local),
                "fleet_ships": 1 + local, "static_pass": True, "static_errors": 0, "static_warnings": 3,
                "installer_smoke": "PASS", "runtime": dict(runtime), "workshop_required_items": "BLOCKED",
            }
            self.release["exact_profiles"][role] = profile
            summary[{"MAIN": "main_profile", "FLEET_8": "fleet8_profile"}[role]] = {
                "compatibility_report_path": report_path, "profile_entries": 2 + local, "ship_count": 1 + local,
            }
            self.json(report_path, {
                "game_version": self.release["game_version"], "source_profile": git_path,
                "profile_file_sha256": profile["file_sha256"], "profile_semantic_sha256": profile["semantic_sha256"],
                "profile_entry_count": 2 + local, "vanilla_entry_count": 1, "workshop_count": 1,
                "local_support_count": local, "crossroute_static_audit": {"pass": True, "errors": 0, "warnings": 3},
                "installer_smoke": {"status": "PASS"}, "exact_profile_runtime": runtime,
                "steam_workshop_required_items_metadata": "BLOCKED",
            })
        self.json(self.release["summary_path"], summary)
        self.pack()

    def pack(self):
        stream = io.BytesIO()
        with ZipFile(stream, "w") as archive:
            for name, body in self.zipped:
                archive.writestr(name, body)
        path = self.release["zip_path"]
        self.files[path] = stream.getvalue()
        self.files[path + ".sha256"] = hashlib.sha256(self.files[path]).hexdigest().encode()

    def json(self, path, obj):
        self.files[path] = json.dumps(obj).encode()

    def path(self, path):
        return path, None

    def git(self, *args):
        expected = ("cat-file", "-s", f"fake:{self.release['zip_path']}")
        if args != expected:
            raise AssertionError(args)
        return str(len(self.files[self.release["zip_path"]])).encode()

    def branch(self, branch):
        return "fake"

    def blob(self, branch, path):
        return self.files[path]

    def validate(self):
        verify_exact_profiles(self, "release/fixture", self.project, self.release)


class ExactProfileTests(unittest.TestCase):
    def test_crlf_zip_and_lf_git_with_same_semantics(self):
        FixtureRepo().validate()

    def test_historical_release_version_can_differ_from_current_project(self):
        f = FixtureRepo()
        self.assertNotEqual(f.project["game_version"], f.release["game_version"])
        f.validate()

    def test_archive_digest_drift(self):
        f = FixtureRepo()
        f.files[f.release["zip_path"] + ".sha256"] = b"wrong"
        with self.assertRaisesRegex(ValueError, "sidecar"):
            f.validate()

    def test_reordered_git_xml_requires_new_evidence(self):
        f = FixtureRepo()
        f.files["release/profiles/MAIN.xml"] = b'<mods name="MAIN"><Workshop id="123"/><Vanilla/></mods>'
        with self.assertRaisesRegex(ValueError, "semantic SHA-256"):
            f.validate()

    def test_missing_second_profile(self):
        f = FixtureRepo()
        f.zipped.pop()
        f.pack()
        with self.assertRaisesRegex(ValueError, "missing from release ZIP"):
            f.validate()

    def test_repeated_profile_path(self):
        f = FixtureRepo()
        name, body = f.zipped[0]
        f.zipped.append((name.replace("\\", "/"), body))
        f.pack()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read_zip_profiles(f, "release/fixture", f.release)

    def test_installer_smoke_not_runtime_evidence(self):
        f = FixtureRepo()
        f.release["exact_profiles"]["MAIN"]["runtime"]["true_round_start"] = "PASS"
        with self.assertRaisesRegex(ValueError, "cannot prove runtime"):
            f.validate()

    def test_false_zip_client_acceptance(self):
        f = FixtureRepo()
        f.release["exact_zip_client_acceptance"] = "PASS"
        with self.assertRaisesRegex(ValueError, "ZIP client acceptance"):
            f.validate()

    def test_count_changes_must_match_xml_and_report(self):
        f = FixtureRepo()
        f.release["exact_profiles"]["FLEET_8"]["entries"] = 36
        with self.assertRaisesRegex(ValueError, "XML entries/counts disagree"):
            f.validate()


class LinkTests(unittest.TestCase):
    def test_relative_links_and_escaped_paths(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            (base / "state file.md").touch()
            repo = Repository(base)
            self.assertTrue(repo.link("docs/INDEX.md", "../state%20file.md#progress"))
            with self.assertRaisesRegex(ValueError, "broken local link"):
                repo.link("docs/INDEX.md", "../missing.md")
            with self.assertRaisesRegex(ValueError, "must stay inside"):
                repo.link("docs/INDEX.md", "../../secrets")
            self.assertFalse(repo.link("docs/INDEX.md", "https://steamcommunity.com/"))
            self.assertFalse(repo.link("docs/INDEX.md", "https://github.com/other/another-repo/blob/main/missing"))


if __name__ == "__main__":
    unittest.main()
