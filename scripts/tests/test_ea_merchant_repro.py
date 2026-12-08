import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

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
