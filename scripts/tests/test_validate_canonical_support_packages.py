from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "validate_canonical_support_packages.py"
spec = importlib.util.spec_from_file_location("canonical_support", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


class ItemCreatedTimerPolicyTests(unittest.TestCase):
    def _scan(self, text: str):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "test.lua"
            p.write_text(text, encoding="utf-8")
            return module.find_item_created_timer_deferrals(p)

    def test_rejects_timer_wait_inside_item_created(self):
        hits = self._scan(
            'Hook.Add("item.created", "x", function(item)\n'
            '  Timer.Wait(function() patch(item) end, 1)\n'
            'end)\n'
        )
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][0], 2)

    def test_accepts_direct_item_created_patch(self):
        hits = self._scan(
            'Hook.Add("item.created", "x", function(item)\n'
            '  if not scoped(item) then return end\n'
            '  patch(item)\n'
            'end)\n'
        )
        self.assertEqual(hits, [])

    def test_ignores_comment_mention(self):
        hits = self._scan(
            'Hook.Add("item.created", "x", function(item)\n'
            '  -- Never call Timer.Wait here\n'
            '  patch(item)\n'
            'end)\n'
        )
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
