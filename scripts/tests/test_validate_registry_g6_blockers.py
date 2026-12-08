import csv
import os
import tempfile
import unittest
from pathlib import Path

import scripts.validate_registry_g6_blockers as gate

class G6BlockerTests(unittest.TestCase):
    def make(self, root, g6, blocker):
        p=Path(root)/"r.csv"
        with p.open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=["RegistryId","Title","G6_StationTransition","Blocker"])
            w.writeheader()
            w.writerow({"RegistryId":"x","Title":"X","G6_StationTransition":g6,"Blocker":blocker})
        return p

    def test_pass_cannot_say_g6_pending(self):
        with tempfile.TemporaryDirectory() as td:
            p=self.make(td,"PASS_PROFILE","G6 station transition remains PENDING; client stays open")
            self.assertEqual(len(gate.find_stale(p)),1)

    def test_pass_may_keep_client_pending(self):
        with tempfile.TemporaryDirectory() as td:
            p=self.make(td,"PASS_PROFILE","Exact-B0 G6 is PASS_PROFILE; graphical ClientGate remains PENDING")
            self.assertEqual(gate.find_stale(p),[])

    def test_pending_row_may_describe_pending(self):
        with tempfile.TemporaryDirectory() as td:
            p=self.make(td,"PENDING","G6 station transition remains PENDING")
            self.assertEqual(gate.find_stale(p),[])

if __name__=="__main__":
    unittest.main()
