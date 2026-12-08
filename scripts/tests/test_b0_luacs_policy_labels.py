from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_b0_luacs_policy_labels as g


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.manifest = (g.ROOT/"filelist.xml").read_bytes()
        self.locale = (g.ROOT/"Texts/SimplifiedChinese.xml").read_bytes()

    def test_only_three_display_names_with_unchanged_serialized_options(self):
        r = g.gate(self.manifest, self.locale)
        self.assertEqual(r["option_identity_unchanged"], ["Disabled", "Prompt", "Enabled"])
        self.assertEqual(3, len(r["language_keys"]))
        self.assertEqual(0, r["script_or_setting_files"])
        self.assertFalse(r["installed_or_enabled"])

    def test_cannot_add_script_config_or_similar_assets_to_manifest(self):
        raw = self.manifest.replace(b'</contentpackage>', b'<Other file="%ModDir%/unsafe.xml"/></contentpackage>')
        with self.assertRaises(ValueError):
            g.gate(raw, self.locale)

    def test_wrong_prefix_or_renamed_option_id_rejected(self):
        with self.assertRaises(ValueError):
            g.gate(self.manifest, self.locale.replace(b".Prompt.", b".Always."))

    def test_upstream_player_or_changed_configuration_cannot_pass_pinned_branch(self):
        with self.assertRaises(ValueError):
            g.gate(self.manifest, self.locale, b'<Configuration/>')
