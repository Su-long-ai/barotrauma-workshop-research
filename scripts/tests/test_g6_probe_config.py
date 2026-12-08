import importlib.util
import pathlib
import tempfile
import types
import unittest
import xml.etree.ElementTree as ET
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = str(ROOT / "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

# Tooling unit tests only exercise pure configuration helpers; avoid adding the
# runtime PTY dependency to the fast gate.
sys.modules.setdefault("pexpect", types.SimpleNamespace())

SPEC = importlib.util.spec_from_file_location(
    "probe_station_transition_g6",
    ROOT / "scripts" / "probe_station_transition_g6.py",
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class TestG6ProbeConfig(unittest.TestCase):
    def test_pins_non_ascii_selected_submarine_in_utf8_server_settings(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            path = root / "serversettings.xml"
            path.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<serversettings ServerName="Synthetic" SelectedSubmarine="Azimuth" />\n',
                encoding="utf-8",
            )
            target = "[LRSS] D-15歼星舰"
            receipt = MOD.pin_server_selected_submarine(root, target)
            parsed = ET.parse(path).getroot()
            self.assertEqual(parsed.attrib["SelectedSubmarine"], target)
            self.assertEqual(receipt["previous"], "Azimuth")
            self.assertEqual(receipt["selected_submarine"], target)
            self.assertEqual(receipt["channel"], "ServerSettings.SelectedSubmarine")
            self.assertEqual(len(receipt["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
