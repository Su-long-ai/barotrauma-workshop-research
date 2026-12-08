import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import b0_safs_economy as probe

class ProbeTests(unittest.TestCase):
    def simulate(self, val=None):
        lines=["initial tick\n"]
        def send(s):
            lines.append(s+"\n")
            if val is not None: lines.append("QYZ_GEAR_EVIDENCE_PHASE="+val+"\n")
        return send, lambda f,n: f("".join(lines)), lambda:"".join(lines)
    def test_native_marker_not_command_echo(self):
        with self.assertRaisesRegex(ValueError, "no independent"):
            probe.ask(*self.simulate(), "PHASE", "return [[value]]")
    def test_reads_native_value(self):
        self.assertEqual(probe.ask(*self.simulate("true|physical_offer:1:120"), "PHASE", "return [[value]]"), "physical_offer:1:120")
    def test_no_success_on_engine_failure(self):
        with self.assertRaisesRegex(ValueError, "native API receipt"):
            probe.ask(*self.simulate("false|type mismatch"), "PHASE", "return [[value]]")
    def test_b0_candidate_only_two_additions(self):
        base, ids, meta=probe.engine.profile(probe.REFERENCE)
        xml=probe.REFERENCE.with_name("QYZ_TEST_B0_SAFS_PROTECTION_V2.xml")
        can, more, _=probe.engine.profile(xml)
        self.assertEqual(meta["profile_file_sha256"],probe.B0)
        self.assertEqual(can[:-1],base)
        self.assertEqual(more,ids+[probe.NEW])
        self.assertEqual(can[-1],("Workshop",{"name":"S.A.F.S","id":probe.NEW}))
if __name__=="__main__":
    unittest.main()
