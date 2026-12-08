"""Synthetic fixture tests for the isolated BT audit. No upstream assets bundled."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from xml.etree import ElementTree as ET

import audit_bt_monsterevent as core
import stage_bt_watcherold_audit as stage

class TraceTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def test_bare_identity_does_not_steal_neighbor_species(self):
        (self.root/"filelist.xml").write_text('<contentpackage><Character file="%ModDir%/custom.xml" /></contentpackage>')
        (self.root/"custom.xml").write_text('<Override><Character SpeciesName="Watcher" /></Override>')
        scope=core.Registered.apply("test",self.root/"filelist.xml")
        self.assertEqual(["Watcher"],[x["species"] for x in scope.rows])
        self.assertFalse(core.resolve_target("Watcherold",[scope])["runtime_identifier_matches"])
        self.assertTrue(core.resolve_target("watcher",[scope])["runtime_identifier_matches"])

    def test_xpath_carries_whole_sibling_ordinal_and_separate_tag_index(self):
        p=self.root/"events.xml"
        p.write_text('<randomevents><other /><eventset identifier="first"><other /><MonsterEvent characterfile="One" /><MonsterEvent characterfile="Two" /></eventset></randomevents>')
        one,two=core.xpath_rows(p)
        self.assertEqual('/randomevents[1]/eventset[1]/monsterevent[1]',one["path"])
        self.assertEqual([1,2],[one["all_elements_index_zero_based"],two["all_elements_index_zero_based"]])
        self.assertEqual(1,one["ancestry"][-1]["all_elements_index_zero_based"])

    def test_rejects_unbounded_manifest_path(self):
        with self.assertRaises(ValueError):
            core.local_norm("%ModDir%/../external.xml")

    def test_stage_rebase_is_reversible_and_never_claims_alias(self):
        self.assertTrue(stage.after_inverse(b"datum [old]",b"[old]",b"[new]"))
        self.assertFalse(stage.after_inverse(b"datum [old] [new]",b"[old]",b"[new]"))

    def test_stage_refuses_game_and_overwrite(self):
        tmp=self.root/"steamapps"; tmp.mkdir()
        with self.assertRaisesRegex(ValueError,"game path is forbidden"):
            stage.stage_folder(tmp/"bt-watcher-audit-test",(),self.root/"vanilla")
        p=self.root/"bt-watcher-audit-exists"; p.mkdir()
        with self.assertRaisesRegex(ValueError,"will not overwrite output"):
            stage.stage_folder(p,(),self.root/"vanilla")

if __name__=="__main__": unittest.main()
