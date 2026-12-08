import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("b0_static", ROOT / "scripts" / "audit_b0_static_compat.py")
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class B0StaticCompatTests(unittest.TestCase):
    def test_archived_profile_matches_canonical_server_sha_and_order(self):
        raw, entries = m.profile_entries()
        server = __import__("json").loads(m.SERVER.read_text(encoding="utf-8"))
        self.assertEqual(m.sha256_bytes(raw), server["profile_sha256"])
        self.assertEqual([x["id"] for x in entries if x["kind"] == "workshop"], server["public_workshop_active"])
        self.assertEqual([x["name"] for x in entries if x["kind"] == "local"], server["required_local_support_names_in_profile_order"])
        self.assertEqual(len(entries), 21)

    def test_collision_requires_two_packages_and_preserves_override_signal(self):
        defs = [
            {"key":["item","x"],"tag":"item","identifier":"X","package_index":0,
             "package":{"name":"a"},"file":"a.xml","explicit_override":False,"filelist_kind":"item"},
            {"key":["item","x"],"tag":"item","identifier":"X","package_index":1,
             "package":{"name":"b"},"file":"b.xml","explicit_override":True,"filelist_kind":"override"},
            {"key":["item","solo"],"tag":"item","identifier":"solo","package_index":1,
             "package":{"name":"b"},"file":"b.xml","explicit_override":False,"filelist_kind":"item"},
        ]
        rows = m.collision_groups(defs)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["classification"], "EXPLICIT_OVERRIDE_PRESENT")

    def test_character_loader_does_not_promote_nested_item_reference(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root/"char.xml").write_text(
                '<Character speciesname="example"><Item identifier="alienblood"/></Character>',
                encoding="utf-8",
            )
            (root/"filelist.xml").write_text(
                '<contentpackage name="x"><Character file="%ModDir%/char.xml"/></contentpackage>',
                encoding="utf-8",
            )
            defs, errors = m.collect_definitions(root, {"name":"x"}, 0)
            self.assertFalse(errors)
            self.assertEqual(defs, [])

    def test_character_file_nested_items_are_not_global_prefab_definitions(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root/"creature.xml").write_text(
                '<Character speciesname="Pelagica"><Inventory>'
                '<Item identifier="alienblood"/><Affliction identifier="bleeding"/>'
                '</Inventory></Character>',
                encoding="utf-8",
            )
            (root/"filelist.xml").write_text(
                '<contentpackage name="x"><Character file="%ModDir%/creature.xml"/></contentpackage>',
                encoding="utf-8",
            )
            defs, errors = m.collect_definitions(root, {"name":"x"}, 0)
            self.assertFalse(errors)
            self.assertEqual(defs, [])

    def test_nested_reference_is_not_counted_as_second_global_definition(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root/"defs.xml").write_text(
                '<Override><Items>'
                '<Item identifier="same"><Affliction identifier="bleeding"/><Item identifier="steel"/></Item>'
                '<Item identifier="sibling"/>'
                '</Items></Override>',
                encoding="utf-8",
            )
            (root/"filelist.xml").write_text(
                '<contentpackage name="x"><Item file="%ModDir%/defs.xml"/></contentpackage>',
                encoding="utf-8",
            )
            defs, errors = m.collect_definitions(root, {"name":"x"}, 0)
            self.assertFalse(errors)
            self.assertEqual({x["identifier"] for x in defs}, {"same", "sibling"})
            self.assertTrue(all(x["explicit_override"] for x in defs))


if __name__ == "__main__":
    unittest.main()
