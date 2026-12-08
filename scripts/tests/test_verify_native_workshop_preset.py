"""Synthetic owner-vs-cache fixtures; never use a real Workshop owner's records."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from xml.etree import ElementTree as ET
from zipfile import ZipFile

spec = importlib.util.spec_from_file_location(
    "native_gate", Path(__file__).resolve().parents[1] / "verify_native_workshop_preset.py"
)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
COLL, BASE, PRIVATE, SOFT, ADD = ("99000000001", "99000000002", "99000000003", "99000000004", "99000000005")
PROFILE = f'<mods name="test"><Vanilla/><Workshop name="Fixture base" id="{BASE}"/><Local name="Fixture Chinese"/></mods>'.encode()
CHINESE = '<?xml version="1.0"?>\n<infotext>合成文字</infotext>\n'.encode()
MANIFEST = b'<contentpackage name="Fixture Chinese"><Text file="%ModDir%/a.xml" /></contentpackage>\n'


class NativeGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()
        self.raw = self.home / "downloads"
        self.raw.mkdir()
        for k in (BASE, PRIVATE, SOFT):
            (self.raw / k).mkdir()
        for n, b in {"filelist.xml": b"foo", "z.xml": b"z", "A.xml": b"a", "Mixed/a.xml": b"nested"}.items():
            p = self.raw / BASE / n
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(b)
        (self.raw / SOFT / "filelist.xml").write_bytes(b"soft")
        self.private = self.raw / PRIVATE
        (self.private / "filelist.xml").write_bytes(MANIFEST)
        (self.private / "a.xml").write_bytes(b"\xef\xbb\xbf" + CHINESE.replace(b"\n", b"\r\n"))
        (self.private / "README.md").write_bytes(b"Allowed unreferenced release notes")
        self.now = datetime.now(timezone.utc)
        self.owner = {"ownerVerified": True, "visibility": "Private", "collectionId": COLL,
                      "checkedUtc": self.now.isoformat(), "uniqueMembers":3, "orderedMemberCount":3,
                      "orderedMembers": [
                          {"id": BASE,"appId": "602960", "visibility": "Public", "ownerIsCollectionOwner": False, "workshopRequired": [SOFT]},
                          {"id": PRIVATE,"appId": "602960", "visibility": "Private", "ownerIsCollectionOwner": True, "workshopRequired": [{"id": BASE}]},
                          {"id": SOFT,"appId": "602960", "visibility": "Public", "ownerIsCollectionOwner": False, "workshopRequired": [BASE]}]}
        sha = gate.sha(PROFILE)
        self.plan = {"schema": 1, "app_id": "602960", "game_version": "1.2.3.4", "collection_id": COLL,
                     "profile_sha256": sha, "source_commit":"a"*40, "preset_name":"合成预设",
                     "runtime_evidence":{"profile_sha256":sha,"checked_out_commit":"b"*40,"artifact_sha256":"c"*64},
                     "public_downloads": {}, "subscribe_only": [SOFT],
                     "owned_supports":{"Fixture Chinese": {
                         "assets": {"filelist.xml": {"method":"raw","sha256":gate.sha(MANIFEST)},
                                    "a.xml":{"method":"utf8-lf","sha256":gate.sha(CHINESE)}},
                         "allowed_non_runtime_documents":["README.md"], "requires_public_before":[BASE]}}}
        for role, method in ((BASE,"windows-runner"),(SOFT,"canonical-tree")):
            files = gate.file_tree(self.raw / role)
            self.plan["public_downloads"][role] = {"method":method,
                "sha256":gate.pack_digest(files,method),"file_count":len(files)}
        self.binding = {"schema":1,"source_profile_sha256":sha,
                         "supports":[{"local_name":"Fixture Chinese","workshop_id":PRIVATE,
                                      "raw_assets": {k:gate.sha((self.private/k).read_bytes()) for k in ("filelist.xml","a.xml")}}]}

    def archive(self, **edits):
        receipt={"status":"PASS","target_game_version":self.plan["game_version"],
                 "checked_out_sha":self.plan["runtime_evidence"]["checked_out_commit"],
                 "profile_file_sha256":self.plan["profile_sha256"],
                 "fresh_windows_lifecycle":{"status":"PASS"},"reload_windows_lifecycle":{"status":"PASS"},
                 "package_payload_fingerprints":[{"folder":BASE,
                     "file_count":self.plan["public_downloads"][BASE]["file_count"],
                     "payload_sha256":self.plan["public_downloads"][BASE]["sha256"]}]}
        receipt.update(edits)
        b=io.BytesIO()
        with ZipFile(b,"w") as zipf:
            zipf.writestr("server.json",gate.encoded(receipt))
        raw=b.getvalue()
        self.plan["runtime_evidence"]["artifact_sha256"]=gate.sha(raw)
        return raw

    def test_archived_runtime_identity_rechecks_exact_zip_hash(self):
        raw=self.archive()
        self.assertRegex(gate.verify_runtime_archive(self.plan,raw),r"^[0-9a-f]{64}$")
        with self.assertRaisesRegex(gate.Blocked,"RUNTIME_ARTIFACT_DIGEST_DRIFT"):
            gate.verify_runtime_archive(self.plan,raw+b"changed")

    def test_archived_runtime_wrong_game_version_fails_even_if_zip_is_pinned(self):
        archived=self.archive(target_game_version="0.0.0.0")
        with self.assertRaisesRegex(gate.Blocked,"RUNTIME_SOURCE_RECEIPT_DRIFT"):
            gate.verify_runtime_archive(self.plan,archived)

    def test_archived_package_plan_wrong_tree_fails_even_if_zip_is_pinned(self):
        archived=self.archive(package_payload_fingerprints=[{"folder":BASE,"file_count":4,"payload_sha256":"0"*64}])
        with self.assertRaisesRegex(gate.Blocked,"RUNTIME_PUBLIC_TREE_PLAN_DRIFT"):
            gate.verify_runtime_archive(self.plan,archived)

    def run_gate(self, profile=PROFILE):
        return gate.verify(self.plan, profile, self.binding, self.owner, self.raw, self.now, 24)

    def blocked(self, code, profile=PROFILE):
        with self.assertRaisesRegex(gate.Blocked, "^" + code + "$"):
            self.run_gate(profile)

    def test_full_closure_keeps_order_and_soft_only(self):
        out, report = self.run_gate()
        r = ET.fromstring(out)
        self.assertEqual(["Vanilla","Workshop","Workshop"], [n.tag for n in r])
        self.assertEqual([BASE,PRIVATE],[n.get("id") for n in r[1:]])
        self.assertEqual([SOFT],report["subscribe_only"])
        self.assertNotIn(SOFT,out.decode())
        self.assertEqual([BASE],report["verified_children"][SOFT])
        self.assertEqual(["README.md"],report["owner_downloads"][PRIVATE]["non_runtime_documents"])
        self.assertEqual("NOT_RUN",report["native_runtime"])

    def test_windows_fingerprint_matches_known_mixed_case_order(self):
        f = gate.file_tree(self.raw / BASE)
        order = ["A.xml", "filelist.xml", "Mixed/a.xml", "z.xml"]
        expected = json.dumps([[n,f[n]] for n in order],ensure_ascii=False,separators=(",",":")).encode()
        self.assertEqual(gate.sha(expected),gate.pack_digest(f,"windows-runner"))

    def test_outdated_profile(self):
        self.blocked("PROFILE_DIGEST_DRIFT", PROFILE+b"\n")

    def test_reordered_dependency(self):
        p = f'<mods><Vanilla/><Local name="Fixture Chinese"/><Workshop id="{BASE}" name="base"/></mods>'.encode()
        for obj,key in ((self.plan,"profile_sha256"),(self.plan["runtime_evidence"],"profile_sha256"),(self.binding,"source_profile_sha256")):
            obj[key]=gate.sha(p)
        self.blocked("UNSATISFIED_LOAD_ORDER",p)

    def test_duplicate_binding_ref_fails(self):
        self.binding["supports"].append(deepcopy(self.binding["supports"][0]))
        self.blocked("DUPLICATE_OWNER_BINDING")

    def test_unknown_new_required_item_fails_closed(self):
        self.owner["orderedMembers"][0]["workshopRequired"].append(ADD)
        self.blocked("UNKNOWN_REQUIRED_ITEM")

    def test_unreachable_soft_item_is_not_conveniently_enabled(self):
        self.owner["orderedMembers"][0]["workshopRequired"] = []
        self.blocked("SUBSCRIPTION_CLOSURE_DRIFT")

    def test_owner_and_privacy_are_not_inferred_from_name(self):
        self.owner["orderedMembers"][1]["ownerIsCollectionOwner"] = False
        self.blocked("WRONG_SUPPORT_OWNER")

    def test_stale_owner_metadata_fails(self):
        self.owner["checkedUtc"] = (self.now-timedelta(hours=25)).isoformat()
        self.blocked("OWNER_SNAPSHOT_STALE")

    def test_actual_raw_tree_changes(self):
        (self.raw / BASE / "A.xml").write_bytes(b"replaced")
        self.blocked("PUBLIC_RAW_BYTES_DRIFT")

    def test_unexpected_added_asset(self):
        (self.private / "intruder.xml").write_bytes(b"unknown")
        self.blocked("UNEXPECTED_SUPPORT_ASSET")

    def test_known_raw_digest_cannot_override_pinned_normalized_content(self):
        p=self.private/"a.xml"
        p.write_bytes(b"different")
        self.binding["supports"][0]["raw_assets"]["a.xml"]=gate.sha(p.read_bytes())
        self.blocked("OWNED_SOURCE_BYTES_DRIFT")

    def test_same_raw_requires_correct_digest_before_eol_normalisation(self):
        (self.private/"a.xml").write_bytes(CHINESE)
        self.blocked("OWNED_RAW_BYTES_DRIFT")

    def test_docs_exemption_does_not_hide_referenced_asset(self):
        p=self.private/"filelist.xml"
        p.write_bytes(MANIFEST.replace(b"a.xml",b"README.md"))
        d=gate.sha(p.read_bytes())
        self.plan["owned_supports"]["Fixture Chinese"]["assets"]["filelist.xml"]["sha256"]=d
        self.binding["supports"][0]["raw_assets"]["filelist.xml"]=d
        self.blocked("DOCUMENT_REFERENCED_BY_RUNTIME")

    def test_symlink_inside_workshop_root_rejected(self):
        path=self.raw/BASE/"linked.xml"
        try:
            path.symlink_to(self.private/"a.xml")
        except OSError as exc:
            self.skipTest(f"symlink capability unavailable: {getattr(exc, 'winerror', exc.errno)}")
        self.blocked("LINK_OR_REPARSE")

    def test_private_reports_never_write_into_game_checkout_or_existing_output(self):
        (self.home/".git").mkdir()
        with self.assertRaisesRegex(gate.Blocked, "GAME_OR_REPO_OUTPUT_FORBIDDEN"):
            gate.output_parent(self.home/"result", self.raw)
        (self.home/".git").rmdir()
        (self.home/"ModLists").mkdir()
        with self.assertRaisesRegex(gate.Blocked, "GAME_OR_REPO_OUTPUT_FORBIDDEN"):
            gate.output_parent(self.home/"ModLists"/"result", self.raw)
        with self.assertRaisesRegex(gate.Blocked, "RAW_CACHE_OUTPUT_FORBIDDEN"):
            gate.output_parent(self.raw/"result", self.raw)
        expected = "OUTPUT_ALREADY_EXISTS" if os.name == "posix" else "OUTPUT_PRIVACY_UNVERIFIED_ON_THIS_OS"
        with self.assertRaisesRegex(gate.Blocked, expected):
            gate.output_parent(self.home/"downloads", self.home/"another-raw-root")

    def test_read_does_not_use_a_different_path_than_was_checked(self):
        (self.home/"inner").mkdir()
        (self.home/"real.txt").write_bytes(b"fixture")
        with self.assertRaisesRegex(gate.Blocked,"PARENT_TRAVERSAL_FORBIDDEN"):
            gate.read_file(self.home/"inner"/".."/"real.txt")
        self.assertEqual(b"fixture",gate.read_file(self.home/"real.txt"))

    def test_output_rejects_explicit_parent_traversal(self):
        (self.home/"inner").mkdir()
        with self.assertRaisesRegex(gate.Blocked,"PARENT_TRAVERSAL_FORBIDDEN"):
            gate.output_parent(self.home/"inner"/".."/"result",self.raw)

    def test_bound_manifest_id_must_match_the_owner_id(self):
        p=self.private/"filelist.xml"
        p.write_bytes(MANIFEST.replace(b"<contentpackage ", f'<contentpackage steamworkshopid="{ADD}" '.encode()))
        d=gate.sha(p.read_bytes())
        self.plan["owned_supports"]["Fixture Chinese"]["assets"]["filelist.xml"]["sha256"]=d
        self.binding["supports"][0]["raw_assets"]["filelist.xml"]=d
        self.blocked("WRONG_SUPPORT_MANIFEST")

    def test_unicode_document_reference_rejects_nonruntime_classification(self):
        extra=self.private/"ÉVIDENCE.md"
        extra.write_text("synthetic")
        (self.private/"README.md").unlink()
        p=self.private/"filelist.xml"
        p.write_bytes(MANIFEST.replace(b"a.xml", "évidence.md".encode()))
        d=gate.sha(p.read_bytes())
        self.plan["owned_supports"]["Fixture Chinese"]["assets"]["filelist.xml"]["sha256"]=d
        self.plan["owned_supports"]["Fixture Chinese"]["allowed_non_runtime_documents"]=["ÉVIDENCE.md"]
        self.binding["supports"][0]["raw_assets"]["filelist.xml"]=d
        self.blocked("DOCUMENT_REFERENCED_BY_RUNTIME")

    def test_cli_check_only_stdout_has_no_owner_identifiers(self):
        (self.home/"runtime.zip").write_bytes(self.archive())
        for name,obj in (("plan",self.plan),("binding",self.binding),("owner",self.owner)):
            (self.home/name).write_bytes(gate.encoded(obj))
        (self.home/"xml").write_bytes(PROFILE)
        opts=["--plan",str(self.home/"plan"),"--plan-sha256",gate.sha((self.home/"plan").read_bytes()),
              "--profile",str(self.home/"xml"),"--runtime-evidence-archive",str(self.home/"runtime.zip"),
              "--private-bindings",str(self.home/"binding"),
              "--owner-snapshot",str(self.home/"owner"),"--raw-download-root",str(self.raw)]
        capture=io.StringIO()
        with redirect_stdout(capture):
            result=gate.cli(opts)
        self.assertEqual(0,result)
        for value in (PRIVATE, COLL, str(self.home), "Fixture Chinese"):
            self.assertNotIn(value,capture.getvalue())
        self.assertFalse((self.home/"NATIVE_WORKSHOP_PRESET.xml").exists())

    def test_explicit_export_writes_only_new_private_directory(self):
        out, report = self.run_gate()
        p=self.home/"private-result"
        if os.name != "posix":
            with self.assertRaisesRegex(gate.Blocked,"OUTPUT_PRIVACY_UNVERIFIED_ON_THIS_OS"):
                gate.persist(p,self.raw,out,report)
            self.assertFalse(p.exists())
            return
        gate.persist(p,self.raw,out,report)
        self.assertEqual({"PRIVATE_READBACK.json","NATIVE_WORKSHOP_PRESET.xml"},{x.name for x in p.iterdir()})
        self.assertEqual(report["native_preset_sha256"],gate.sha((p/"NATIVE_WORKSHOP_PRESET.xml").read_bytes()))
        self.assertEqual(PRIVATE,json.loads((p/"PRIVATE_READBACK.json").read_bytes())["active_order"][1])
        with self.assertRaisesRegex(gate.Blocked,"OUTPUT_ALREADY_EXISTS"):
            gate.persist(p,self.raw,out,report)

if __name__ == "__main__":
    unittest.main()
