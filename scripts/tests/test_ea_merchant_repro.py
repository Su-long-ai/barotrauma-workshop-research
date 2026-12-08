import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import ea_merchant_repro as repro

from ea_merchant_repro import (
    BASE, COMPACT, RICH, inventory, profile_lock, tree_sha, workshop_source,
)
from preplay_exact_server import AMMO_LOG, GUN_LOG, merchant_control_result, omit_expected_stock_errors


class EAReproTests(unittest.TestCase):
    def test_both_profiles_are_git_pinned_and_reject_every_byte_change(self):
        for name,count in ((RICH,23),(COMPACT,13)):
            raw=subprocess.check_output(["git","show",f"{BASE}:release/steam-ready-v1/profiles/{name}"])
            self.assertEqual(profile_lock(name,raw)["workshop_count"],count)
            with self.assertRaisesRegex(ValueError,"profile drift"):
                profile_lock(name,raw+b"\n")
        with self.assertRaisesRegex(ValueError,"pinned rich or compact"):
            profile_lock("anything.xml",b"")

    def test_inventory_is_order_independent_but_includes_unknown_files_and_subdir(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            p,q=Path(a),Path(b)
            (p/"b").mkdir()
            (p/"a").write_bytes(b"123")
            (p/"b"/"c").write_bytes(b"abc")
            (q/"a").write_bytes(b"123")
            (q/"b").mkdir()
            (q/"b"/"c").write_bytes(b"abc")
            self.assertEqual(tree_sha(inventory(p)),tree_sha(inventory(q)))
            (q/"b"/"c").write_bytes(b"def")
            self.assertNotEqual(tree_sha(inventory(p)),tree_sha(inventory(q)))
            (q/"b"/"c").write_bytes(b"abc")
            (q/"unknown.txt").touch()
            self.assertNotEqual(tree_sha(inventory(p)),tree_sha(inventory(q)))

    @unittest.skipUnless(os.name=="posix", "POSIX test does not require privileged Windows symlink creation")
    def test_inventory_refuses_symlink_and_case_ambiguity(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            p,q=Path(a),Path(b)
            (q/"outside").write_bytes(b"123")
            (p/"link").symlink_to(q/"outside")
            with self.assertRaisesRegex(ValueError,"symlink"):
                inventory(p)
            (p/"link").unlink()
            (p/"same.xml").touch()
            (p/"Same.xml").touch()
            with self.assertRaisesRegex(ValueError,"ambiguous"):
                inventory(p)

    def test_source_must_have_steam_origin_layout(self):
        with TemporaryDirectory() as a:
            q=Path(a)/"steamapps/workshop/content/602960/2764968387"
            q.mkdir(parents=True)
            self.assertEqual(workshop_source(q),q)
            with self.assertRaisesRegex(ValueError,"Steam/SteamCMD"):
                workshop_source(Path(a))

    def test_staging_both_profiles_never_writes_source_and_cleans_up_even_on_error(self):
        def raw(name):
            return subprocess.check_output(["git","show",f"{BASE}:release/steam-ready-v1/profiles/{name}"])
        with TemporaryDirectory() as a:
            source=Path(a)/"steamapps/workshop/content/602960/2764968387"
            (source/"NPCs").mkdir(parents=True)
            f=source/"NPCs/demo.xml"
            f.write_bytes(b"stock npc")
            (source/"filelist.xml").write_bytes(b"stock manifest")
            (source/"unrelated.txt").write_bytes(b"stock extra resource")
            rows=repro.inventory(source)
            replacement=b"patched npc"
            next_manifest=b"patched manifest"
            with patch.multiple(repro, SOURCE_TREE=repro.tree_sha(rows),
                                prepare_overlay=lambda _: (Path("NPCs/demo.xml"), replacement, {}),
                                EXPERIMENT_PATCHED_NPC_SHA=repro.digest(replacement),
                                EXPECTED_FILELIST=repro.digest(next_manifest),
                                expected_manifest=lambda _: next_manifest):
                seen=[]
                for profile in (RICH,COMPACT):
                    with repro.isolated_ea_copy(source,profile,raw(profile)) as (target,r):
                        self.assertTrue(target.exists())
                        self.assertEqual(r["profile"]["name"],profile)
                        self.assertEqual(repro.inventory(source),rows)
                        self.assertEqual((target/"NPCs/demo.xml").read_bytes(),replacement)
                        seen.append(r["patched_tree_sha256"])
                    self.assertFalse(target.parent.exists())
                self.assertEqual(seen[0],seen[1])
                with self.assertRaisesRegex(RuntimeError,"intentional exception"):
                    with repro.isolated_ea_copy(source,RICH,raw(RICH)) as (target,_):
                        raise RuntimeError("intentional exception")
                self.assertFalse(target.parent.exists())
                self.assertEqual(repro.inventory(source),rows)
                (source/"unrelated.txt").write_bytes(b"drift outside the two touched files")
                with self.assertRaisesRegex(ValueError,"full input tree drift"):
                    with repro.isolated_ea_copy(source,RICH,raw(RICH)):
                        self.fail("unrelated byte drift must not create a stage")

    def test_expected_stock_error_cannot_hide_unrelated_or_pre_control_failure(self):
        old='Tried to spawn "merchantmedical" with the item "scp_357mag". Matching item prefab not found.'
        before=old+"\n"
        positive=GUN_LOG+"\n"+(AMMO_LOG+"\n")*6
        after=GUN_LOG+"\n"+(old+"\n")*6+'Fatal Error: unrelated\n'
        self.assertEqual(merchant_control_result(positive,after), {
            "patched_cartridges_created":6,"patched_guns_created":1,"patched_missing_prefab":0,
            "stock_cartridges_created":0,"stock_guns_created":1,"stock_missing_prefab":6})
        self.assertEqual(omit_expected_stock_errors(before+after,len(before)),
                         before+GUN_LOG+'\nFatal Error: unrelated\n')
