import contextlib
import io
import json
import os
import subprocess
import stat
from types import SimpleNamespace
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

import build_preplay_delivery as build
import install_preplay as play

P="QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml"
SHA="a"*40
APP=build.BASE+"collection/WORKSHOP_IDS_V2.txt"


class FakeRepo:
    sha=SHA
    def __init__(self):
        self.blobs={}
    def read(self,p):
        return self.blobs[p]
    def files(self,root):
        return ((path, path) for path in sorted(self.blobs) if path.startswith(root))
    def body(self,p):
        return self.blobs[p]


class BundleTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.repo=FakeRepo()
        self.repo.blobs[build.PROFILES+P]=profile=b'<mods name="x"><Vanilla/><Workshop id="101" name="Root"/><Local name="QYZ CN"/></mods>\n'
        self.path=build.PKGS+"QYZ_CN"
        self.repo.blobs[self.path+"/filelist.xml"]=b'<contentpackage name="QYZ CN" />\n'
        self.repo.blobs[self.path+"/Texts/CN.xml"]=b'<Text/>\n'
        self.repo.blobs[build.PKGS+"QYZ_OTHER/filelist.xml"]=b'<contentpackage name="QYZ Other"/>\n'
        self.repo.blobs[build.PKGS+"QYZ_OTHER/original_asset.sub"]=b"third-party not selected"
        self.repo.blobs[APP]=b"101\n202\n"
        self.active=self.root/"Workshop"/"101";self.active.mkdir(parents=True)
        (self.active/"filelist.xml").write_bytes(b'<contentpackage name="Root" />\n')
        (self.active/"content.xml").write_bytes(b"<item/>\n")
        soft=self.root/"Workshop"/"202";soft.mkdir()
        (soft/"filelist.xml").write_bytes(b'<contentpackage name="Dependency"/>\n')
        self.data=self.root/"Barotrauma";self.data.mkdir()
        self.profile_settings=self.data/"config_player.xml"
        self.profile_settings.write_bytes(b"<config>preserve</config>")
        self.manifest=self.root/"appmanifest_602960.acf"
        self.manifest.write_text('"AppState"\n{\n"appid" "602960"\n"buildid" "345"\n}\n',encoding="utf-8")
        def receipt(wid,children):
            return {"id":wid,"children":children,"declaredChildren":len(children),"status":"OK","visibility":"Public"}
        steam={"generated_utc":"2026-12-08T12:00:00Z","application":"Barotrauma App ID 602960",
               "workshop_public_rows":[receipt("101",["202"]),receipt("202",["101"])],
               "collection_readback":{"private_support_ids":["NEVER EXPORT"]}}
        self.repo.blobs["receipt.json"]=play.json_bytes(steam)
        self.repo.blobs["candidate.json"]=play.json_bytes({"target":P,"target_digest":play.digest(profile),
                    "profile_order":["Vanilla","101","QYZ CN"],"entries":3,"workshop":1,"local":1})
        es,semantic=build.game_entries(profile)
        packages,_=build.local_payload(self.repo,es)
        self.approval={"schema":1,"source_commit":SHA,"profile_sha256":play.digest(profile),
                       "semantic_sha256":semantic,"game_version":"1.15.34.1","user_gameplay_unclaimed":True,
                       "steam_required_items_receipt_sha256":play.digest(self.repo.blobs["receipt.json"]),
                       "local_tree_sha256":{p["directory"]:p["tree_sha256"] for p in packages},
                       "steam_client_build_id":"345",
                       "gates":{k:{"status":"PASS","checked_out_sha":SHA,"profile_sha256":play.digest(profile),
                                   "evidence_sha256":"b"*64,"evidence_url":"https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/1"}
                               for k in build.EXACT_GATES},
                       "workshop":{"101":{"tree_sha256":play.tree_digest(play.files_at(self.active)),
                                          "filelist_sha256":play.digest((self.active/"filelist.xml").read_bytes())},
                                   "202":{"filelist_sha256":play.digest((soft/"filelist.xml").read_bytes())}}}

    def build(self,name,approval=True):
        p=self.root/(name+".zip")
        a=play.json_bytes(self.approval) if approval else None
        with contextlib.redirect_stdout(io.StringIO()):
            info,h=build.build(self.repo,P,"candidate.json","receipt.json",p,approval=a,approval_hash=play.digest(a) if a else None)
        return p,info,h

    def extract(self,approval=True):
        p,i,h=self.build("one",approval)
        where=self.root/"bundle"
        with zipfile.ZipFile(p) as z:
            z.extractall(where)
        return where,i

    def apply(self,where,check=lambda:False):
        return play.apply(where,self.data,[self.root/"Workshop"],[self.manifest],check=check)

    def test_diagnostics_no_install_and_reproducible(self):
        p,i,h=self.build("check",False)
        p2,i2,h2=self.build("same",False)
        self.assertEqual(p.read_bytes(),p2.read_bytes())
        self.assertEqual(h,h2)
        with zipfile.ZipFile(p) as z:
            self.assertNotIn("Install-QYZ.cmd",z.namelist())
            self.assertFalse(any("original_asset" in x for x in z.namelist()))
            self.assertNotIn(b"NEVER EXPORT",z.read("evidence/steam_public_workshop.json"))
            self.assertIn(b"SUBSCRIBE_ONLY,202",z.read("WORKSHOP_SUBSCRIPTIONS.csv"))
            self.assertIn(b",101,Root",z.read("LOAD_ORDER.csv"))
        folder,i=self.extract(False)
        with self.assertRaisesRegex(ValueError,"diagnostic bundle"):
            self.apply(folder)
        self.assertEqual(list(self.data.iterdir()),[self.profile_settings])

    def test_install_idempotent_rollback_preserves_preexisting_and_active_settings(self):
        folder,i=self.extract()
        existing_local=self.data/"LocalMods"/"QYZ_CN"
        existing_local.mkdir(parents=True)
        (existing_local/"filelist.xml").write_bytes(self.repo.blobs[self.path+"/filelist.xml"])
        (existing_local/"Texts").mkdir()
        (existing_local/"Texts"/"CN.xml").write_bytes(self.repo.blobs[self.path+"/Texts/CN.xml"])
        status,journal=self.apply(folder)
        self.assertEqual(status,"INSTALLED")
        self.assertEqual(self.apply(folder),("NO_CHANGE",None))
        self.assertTrue((self.data/"ModLists"/i["profile_name"]).is_file())
        play.rollback(folder,self.data,journal,check=lambda:False)
        play.rollback(folder,self.data,journal,check=lambda:False)
        self.assertFalse((self.data/"ModLists"/i["profile_name"]).exists())
        self.assertTrue(existing_local.is_dir())
        self.assertEqual(self.profile_settings.read_bytes(),b"<config>preserve</config>")

    def test_reparse_metadata_on_pre312_pathlib(self):
        self.assertTrue(play.is_reparse_stat(SimpleNamespace(st_mode=stat.S_IFDIR,st_file_attributes=0x400)))
        self.assertFalse(play.is_reparse_stat(SimpleNamespace(st_mode=stat.S_IFDIR,st_file_attributes=0)))
        self.assertTrue(play.is_reparse_stat(SimpleNamespace(st_mode=stat.S_IFLNK)))

    def test_default_discovery_uses_steam_game_install_directory(self):
        lib=self.root/"Library"/"steamapps"
        game=lib/"common"/"Barotrauma"
        game.mkdir(parents=True)
        (game/"Barotrauma.exe").touch()
        (game/"config_player.xml").touch()
        (lib/"appmanifest_602960.acf").write_text('"installdir" "Barotrauma"\n',encoding="utf-8")
        self.assertEqual(play.data_default([lib]),game)

    def test_preflight_is_read_only(self):
        folder,i=self.extract()
        rec=play.preflight(folder,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False)
        self.assertEqual(rec["status"],"PRECHECK_PASS")
        self.assertEqual(len(rec["additions"]),2)
        self.assertFalse(rec["game_settings_written"])
        self.assertEqual(list(self.data.iterdir()),[self.profile_settings])
        with self.assertRaisesRegex(ValueError,"running"):
            play.preflight(folder,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:True)

    def test_fresh_install_and_full_rollback(self):
        folder,i=self.extract()
        status,journal=self.apply(folder)
        self.assertEqual(status,"INSTALLED")
        self.assertEqual(len(json.loads(journal.read_text())["created"]),2)
        self.assertEqual(self.apply(folder),("NO_CHANGE",None))
        play.rollback(folder,self.data,journal,check=lambda:False)
        self.assertFalse((self.data/"LocalMods"/"QYZ_CN").exists())
        self.assertFalse((self.data/"ModLists"/i["profile_name"]).exists())

    def test_modified_since_install_preserved_on_rollback(self):
        folder,i=self.extract()
        _,journal=self.apply(folder)
        d=self.data/"ModLists"/i["profile_name"]
        d.write_bytes(b"custom")
        with self.assertRaisesRegex(ValueError,"modified"):
            play.rollback(folder,self.data,journal,check=lambda:False)
        self.assertEqual(d.read_bytes(),b"custom")

    def test_reject_running_unknown_package_and_duplicate_name(self):
        folder,i=self.extract()
        with self.assertRaisesRegex(ValueError,"running"):
            self.apply(folder,lambda:True)
        conflict=self.data/"LocalMods"/"QYZ_CN"
        conflict.mkdir(parents=True)
        (conflict/"filelist.xml").write_bytes(b"<contentpackage/>")
        with self.assertRaisesRegex(ValueError,"refusing to overwrite"):
            self.apply(folder)
        conflict.rename(conflict.with_name("OtherFolder"))
        (conflict.with_name("OtherFolder")/"filelist.xml").write_bytes(b'<contentpackage name="QYZ CN"/>')
        with self.assertRaisesRegex(ValueError,"declares same name"):
            self.apply(folder)

    def test_windows_pure_xml_variant_is_kept_and_not_rollback_target(self):
        root,index=self.extract()
        exact=index["local_packages"][0]["accepted_existing_xml_crlf"]
        p=self.data/"LocalMods"/"QYZ_CN"
        (p/"Texts").mkdir(parents=True)
        for name,sha in exact.items():
            raw=(root/"local_packages"/"QYZ_CN"/name).read_bytes().replace(b"\n",b"\r\n")
            self.assertEqual(play.digest(raw),sha)
            (p/name).write_bytes(raw)
        check=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False)
        self.assertEqual(check["existing_packages_untouched"][0]["status"],"EXPLICIT_XML_CRLF_NO_WRITE")
        self.assertEqual(check["status"],"PRECHECK_PASS")
        _,journal=self.apply(root)
        self.assertEqual(len(json.loads(journal.read_text())["created"]),1)
        play.rollback(root,self.data,journal,check=lambda:False)
        self.assertEqual(play.files_at(p),exact)
        self.assertFalse(play.explicit_xml_crlf({"x.xml":b"<x />\n","run.lua":b"return true\n"}))

    def make_link(self, link, path):
        if os.name=="nt":
            r=subprocess.run(["cmd.exe","/d","/c","mklink","/J",str(link),str(path)],capture_output=True)
            if r.returncode!=0:
                self.skipTest("junction unavailable in this fixture")
        else:
            link.symlink_to(path,target_is_directory=True)
        def cleanup():
            if os.name=="nt":
                link.rmdir()
            else:
                link.unlink()
        self.addCleanup(cleanup)

    def test_only_known_direct_reparse_targets_can_clear_name_uniqueness(self):
        root,_=self.extract()
        local=self.data/"LocalMods"
        local.mkdir()
        good=local/"Known_Workshop_Cache"
        self.make_link(good,self.active)
        p=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False)
        self.assertEqual(p["status"],"PRECHECK_PASS")
        self.assertEqual(p["local_reparse"]["in_scope_readonly"],1)
        self.assertEqual((self.active/"filelist.xml").read_bytes(),b'<contentpackage name="Root" />\n')
        other=self.root/"OutsideScope"; other.mkdir()
        (other/"filelist.xml").write_bytes(b"<not intentionally parseable")
        self.make_link(local/"Not_Authorized",other)
        p=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False)
        self.assertEqual(p["status"],"BLOCKED")
        self.assertEqual(p["local_reparse"]["unresolved"],{"OUTSIDE_KNOWN_GAME_ROLES":1})
        self.assertEqual(p["additions"],[])
        self.assertTrue((other/"filelist.xml").is_file())
        self.assertFalse(any((self.data/"ModLists").glob("*.xml")))

    def test_selected_reparse_target_is_never_written_even_inside_scope(self):
        root,index=self.extract()
        local=self.data/"LocalMods"; local.mkdir()
        self.make_link(local/"QYZ_CN",self.active)
        p=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False)
        self.assertEqual(p["status"],"BLOCKED")
        self.assertIn("selected target is an existing reparse point",p["blockers"][0])
        self.assertEqual((self.active/"content.xml").read_bytes(),b"<item/>\n")

    def test_verified_project_root_skips_only_confirmed_absent_package_and_matches_dlc_alias(self):
        root,_=self.extract()
        local=self.data/"LocalMods";local.mkdir()
        project=self.root/"baro_mod_sources";project.mkdir()
        plain=project/"known-folder";plain.mkdir()
        (plain/"filelist.xml").write_bytes(b'<contentpackage name="Unrelated"/>')
        missing=project/"target-gone";missing.mkdir()
        nofile=project/"no-filelist";nofile.mkdir()
        self.make_link(local/"Known",plain)
        self.make_link(local/"Dead",missing)
        self.make_link(local/"Empty",nofile)
        missing.rmdir()
        before=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False)
        self.assertEqual(before["status"],"BLOCKED")
        after=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False,project_roots=[project])
        self.assertEqual(after["status"],"PRECHECK_PASS")
        self.assertEqual(after["local_reparse"]["inactive_verified"],{"CONFIRMED_MISSING_TARGET":1,"CONFIRMED_NO_FILELIST":1})
        self.assertEqual(after["local_reparse"]["in_scope_readonly"],1)
        dlc=self.data/"DLC"/"QYZ_CN";dlc.mkdir(parents=True)
        (dlc/"filelist.xml").write_text('<contentpackage name="DLC Proper" altnames="Other， QYZ CN "/>',encoding="utf-8")
        p=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False,project_roots=[project])
        self.assertEqual(p["status"],"BLOCKED")
        self.assertIn("declares same name or alias",p["blockers"][0])
        with self.assertRaisesRegex(ValueError,"verified game-specific"):
            play.authorized_project_roots([self.root])

    def test_known_source_reparse_chains_oversized_metadata_never_clear(self):
        root,_=self.extract()
        local=self.data/"LocalMods";local.mkdir()
        project=self.root/"baro_mod_sources";project.mkdir()
        elsewhere=self.root/"OutOfScope";elsewhere.mkdir()
        (elsewhere/"filelist.xml").write_bytes(b'<contentpackage name="Unrelated"/>')
        self.make_link(project/"SecondHop",elsewhere)
        self.make_link(local/"FirstHop",project/"SecondHop")
        oversized=project/"Large";oversized.mkdir()
        (oversized/"filelist.xml").write_bytes(b"X"*(play.MAX_DISCOVERY_FILELIST+1))
        self.make_link(local/"Large",oversized)
        p=play.preflight(root,self.data,[self.root/"Workshop"],[self.manifest],check=lambda:False,project_roots=[project])
        self.assertEqual(p["status"],"BLOCKED")
        self.assertEqual(p["local_reparse"]["unresolved"],{"CHAINED_OR_UNSAFE_REPARSE":1,"FILELIST_UNPARSEABLE":1})

    def test_mod_copy_accepts_only_known_metadata_and_identical_resource_tree(self):
        raw=self.active
        wid="101"
        update=1796550123
        f=raw/"filelist.xml"
        f.write_text('<contentpackage name="Root" gameversion="1.15.34.1" modversion="1.2.3" corepackage="False" AccentColor="x"><Item file="%ModDir%/content.xml"/></contentpackage>',encoding="utf-8")
        dest=self.root/"Installed"/wid; dest.mkdir(parents=True)
        g=dest/"filelist.xml"
        nodes='<Item file="%ModDir%/content.xml"/>'
        good=f'<contentpackage name="Root" steamworkshopid="{wid}" corepackage="false" modversion="1.2.3" gameversion="1.15.34.1" installtime="{update}">{nodes}</contentpackage>'
        g.write_text(good,encoding="utf-8")
        (dest/"content.xml").write_bytes((raw/"content.xml").read_bytes())
        m=play.files_at(raw)
        self.assertEqual(play.verified_extracted_tree(raw,dest,wid,m,None,True,update),"FILELIST_ONLY_VERIFIED")
        for bad in [good.replace(str(update),"1796550444"),good.replace("1.2.3","9.9.9"),
                    good.replace("content.xml","other.xml"),good.replace('name="Root"','name="Root" altered="x"'),
                    good.replace('steamworkshopid="101"','steamworkshopid="202"')]:
            g.write_text(bad,encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"unapproved extracted filelist"):
                play.verified_extracted_tree(raw,dest,wid,m,None,True,update)
        g.write_text(good,encoding="utf-8")
        (dest/"content.xml").write_bytes(b"arbitrary edit")
        with self.assertRaisesRegex(ValueError,"extracted assets not verified"):
            play.verified_extracted_tree(raw,dest,wid,m,None,True,update)

    def test_luacs_cache_allowance_only_exact_bytes_and_runtime_identity(self):
        wid=play.LUACS_ITEM
        update=1796531342
        raw=self.root/"raw-luacs";raw.mkdir()
        x=raw/"filelist.xml"
        x.write_text('<contentpackage name="LuaCsForBarotrauma"> <Item file="%ModDir%/source.xml"/> </contentpackage>',encoding="utf-8")
        (raw/"Config").mkdir()
        (raw/play.LUACS_SETTINGS).write_bytes(b"raw-config")
        (raw/"source.xml").write_bytes(b"<x/>")
        dest=self.root/"cache";dest.mkdir()
        (dest/"filelist.xml").write_text(f'<contentpackage name="LuaCsForBarotrauma" steamworkshopid="{wid}" corepackage="false" altnames="LuaCsForBarotrauma" installtime="{update}"><Item file="%ModDir%/source.xml"/></contentpackage>',encoding="utf-8")
        (dest/"Config").mkdir()
        (dest/play.LUACS_SETTINGS).write_bytes(b"officially-tested-cache-config")
        (dest/play.LUACS_BACKUP).write_bytes(b"raw-config")
        (dest/"source.xml").write_bytes(b"<x/>")
        m=play.files_at(raw)
        with self.assertRaisesRegex(ValueError,"extracted assets"):
            play.verified_extracted_tree(raw,dest,wid,m,None,True,update)
        p={"schema":1,"workshop_id":wid,"settings_path":play.LUACS_SETTINGS,"backup_path":play.LUACS_BACKUP,
           "settings_raw_sha256":play.digest(b"raw-config"),"settings_cache_sha256":play.digest(b"officially-tested-cache-config"),
           "backup_sha256":play.digest(b"raw-config"),
           "runtime":{"status":"PASS","source_commit":SHA,"profile_sha256":"9"*64,
                      "settings_sha256":play.digest(b"officially-tested-cache-config"),"evidence_url":"https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/123",
                      "evidence_sha256":"b"*64,"evidence_checked_out_sha":"c"*40,"source_payload_match":True}}
        idx={"source_commit":SHA,"profile_sha256":"9"*64,"workshop":{"items":[{"id":wid,"activation":"ACTIVE"}]}}
        self.assertEqual(play.read_cache_policy(p,idx,idx),p)
        self.assertEqual(play.verified_extracted_tree(raw,dest,wid,m,p,True,update),"LUA_SETTINGS_EXACT_RUNTIME_BOUND")
        p["runtime"]["source_payload_match"]=False
        with self.assertRaisesRegex(ValueError,"runtime PASS"):
            play.read_cache_policy(p,idx,idx)
        p["runtime"]["source_payload_match"]=True
        (dest/play.LUACS_BACKUP).write_bytes(b"unconfirmed")
        with self.assertRaisesRegex(ValueError,"extracted assets"):
            play.verified_extracted_tree(raw,dest,wid,m,p,True,update)

    def test_unsigned_manifest_cannot_grant_cache_policy(self):
        folder,_=self.extract()
        f=folder/"BUNDLE.json"
        j=json.loads(f.read_text(encoding="utf-8"))
        j["workshop_cache_policy"]={"arbitrary_override":True}
        f.write_bytes(play.json_bytes(j))
        with self.assertRaisesRegex(ValueError,"differs between approval and bundle"):
            play.read_bundle(folder)

    def test_reject_wrong_steam_version_active_tree_and_tamper(self):
        folder,i=self.extract()
        orig=self.manifest.read_text()
        self.manifest.write_text(orig.replace("345","999"))
        with self.assertRaisesRegex(ValueError,"build"):
            self.apply(folder)
        self.manifest.write_text(orig)
        c=self.active/"content.xml"; original=c.read_bytes(); c.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"verified tree"):
            self.apply(folder)
        c.write_bytes(original)
        file=folder/"profile"/i["profile_name"]
        file.write_bytes(file.read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError,"profile bytes"):
            self.apply(folder)

    def test_reject_stale_gate_and_unproven_candidate(self):
        self.approval["gates"]["true_round_start"]["checked_out_sha"]="f"*40
        with self.assertRaisesRegex(ValueError,"not an exact PASS"):
            self.build("bad")
        self.repo.blobs[build.PROFILES+P]+=b" "
        with self.assertRaisesRegex(ValueError,"digest/order"):
            self.build("bad2",False)

    def test_reject_incomplete_required_items_public_receipt(self):
        r=json.loads(self.repo.blobs["receipt.json"])
        r["workshop_public_rows"][1]["visibility"]="Private"
        self.repo.blobs["receipt.json"]=play.json_bytes(r)
        with self.assertRaisesRegex(ValueError,"incomplete public"):
            self.build("bad",False)


if __name__=="__main__":
    unittest.main()
