from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import verify_b0_same_support_locale_upgrade as g


class CandidateTest(unittest.TestCase):
    def setUp(self):
        self.lua=g.read(g.LUA)
        self.bhu=g.read(g.BHU)

    def test_same_2_items_no_extra_deps_and_windows_only(self):
        r=g.gate(self.lua,self.bhu)
        self.assertEqual(r["new_required_workshop_members"],0)
        self.assertEqual(r["luacs_existing_keys"],22)
        self.assertEqual(r["luacs_display_added"],3)
        self.assertEqual(r["live_gui"],"NOT_RUN")

    def test_do_not_include_copied_announcements_or_config(self):
        self.bhu["Announcements/Announcements.xml"]=b"<test />"
        with self.assertRaisesRegex(ValueError,"extra source/config/third-party"):
            g.gate(self.lua,self.bhu)

    def test_cannot_turn_current_text_policy_into_config(self):
        self.lua["Config/SettingsShared.xml"]=b"<test />"
        with self.assertRaises(ValueError):
            g.gate(self.lua,self.bhu)

    def test_cannot_propagate_to_server_or_unverified_platform(self):
        self.bhu["ModConfig.xml"]=self.bhu["ModConfig.xml"].replace(b'Platform="Windows"',b'Platform="Linux"')
        with self.assertRaisesRegex(ValueError,"platform target"):
            g.gate(self.lua,self.bhu)

    def test_cannot_change_original_betterhealth_text(self):
        self.bhu[g.TEXT]+=b"\n"
        with self.assertRaisesRegex(ValueError,"existing BetterHealthUI text changed"):
            g.gate(self.lua,self.bhu)
