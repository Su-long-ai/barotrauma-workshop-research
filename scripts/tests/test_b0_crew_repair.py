"""Negative controls for the repair claim; no game started by unit tests."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from b0_crew_repair import evaluate, parse_row


def row(**fields):
    defaults = dict(device_id=114, identifier="junctionbox", same_main=True, device_hull=10,
                    condition_raw=75.0, condition_pct=100.0, threshold=80.0, bot_id=554,
                    is_bot=True, team="Team1", bot_hull=10, is_off=True, fixer_id=0,
                    fixer_action="None", selected_id=0, objective="idle", item_full=False,
                    device_removed=False, bot_dead=False, order="none")
    return {**defaults, **fields}


class TestRepairEvidence(unittest.TestCase):
    def setUp(self):
        self.base = row(), row(condition_pct=24,condition_raw=18), row(condition_pct=24,condition_raw=18)
        self.active = [row(is_off=False,fixer_id=554,fixer_action="Repair",selected_id=114,
                           condition_pct=c,condition_raw=c*.75) for c in (27,40,85,100)]

    def state(self, rows=None, base=None, mode="autonomous"):
        return evaluate(*(base or self.base), self.active if rows is None else rows, mode)["status"]

    def test_named_repair_and_causal_recovery(self):
        self.assertEqual(self.state(), "PASS_SERVER_AUTONOMOUS_REPAIR")

    def test_one_tick_no_rise_is_not_repair(self):
        self.assertEqual(self.state(self.active[:1]), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")

    def test_wrong_repairer_and_self_recovery_do_not_pass(self):
        self.assertEqual(self.state([{**r,"fixer_id":555} for r in self.active]), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")
        self.assertEqual(self.state([{**r,"fixer_action":"Tinker"} for r in self.active]), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")
        self.assertEqual(self.state([{**r,"selected_id":151} for r in self.active]), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")
        self.assertEqual(self.state([{**r,"condition_raw":18} for r in self.active]), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")

    def test_target_or_actor_change_is_not_same_repair(self):
        self.assertEqual(self.state([{**r, "device_id":191} for r in self.active]), "INCONCLUSIVE_IDENTITY")
        self.assertEqual(self.state([{**r, "bot_id":559} for r in self.active]), "INCONCLUSIVE_IDENTITY")

    def test_active_without_controls_is_not_credit(self):
        bad_off = (*self.base[:2], {**self.base[2], "is_off":None})
        rising = (*self.base[:2],{**self.base[2],"condition_pct":29})
        self.assertEqual(self.state(base=bad_off),"INCONCLUSIVE_CONTROL")
        self.assertEqual(self.state(base=rising),"INCONCLUSIVE_CONTROL")

    def test_received_order_cannot_count_as_autonomous(self):
        ordered = [{**r, "order": "repairsystems"} for r in self.active]
        self.assertEqual(self.state(ordered), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")
        self.assertEqual(self.state(ordered,mode="ordered"), "PASS_SERVER_ORDERED_REPAIR")

    def test_only_consecutive_verified_samples_count(self):
        rows = [self.active[0], {**self.active[1], "fixer_id": 555}, self.active[2],
                {**self.active[3], "fixer_id": 0}]
        self.assertEqual(self.state(rows), "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY")

    def test_parse_only_complete_finite_values(self):
        raw="114|junctionbox|true|10|75|nan|80|554|true|Team1|10|true|0|None|0|idle|true|false|false|none"
        self.assertIsNone(parse_row(raw)["condition_pct"])
        self.assertEqual(parse_row(raw)["device_id"], 114)
        with self.assertRaises(ValueError):
            parse_row("114|junctionbox")


if __name__ == "__main__":
    unittest.main()
