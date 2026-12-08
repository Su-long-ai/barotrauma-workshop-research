import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "validate_g6_result", ROOT / "scripts" / "validate_g6_result.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def phase1():
    return {
        "phase_pass": True,
        "a_save": {"current_index": 10},
        "b_save": {"current_index": 11},
        "destination_ab_index": 11,
        "destination_ab_location": {"name": "B Station", "type": "Outpost"},
        "selected_destination_reached": True,
        "selection_ab_production_request": {"flag_consumed": True, "send_marker_seen": True},
        "leave_a_production_request": {"flag_consumed": True, "send_marker_seen": True},
        "selection_ab_permission": {"permission": "ManageMap", "explicit_rejection": False},
        "transition_signal_seen": True,
        "controlled_acceleration": "teleportsub endoutpost",
        "b_outpost_round_started": True,
        "client_initial_ingame": {"ingame": 1},
        "client_ab_ingame": {"ingame": 1},
        "client_initial_has_character": True,
        "client_has_character": True,
        "hard_errors": [],
    }


def phase2():
    return {
        "phase_pass": True,
        "b_save": {"current_index": 11},
        "destination_bc_index": 12,
        "destination_bc_location": {"name": "C Route Node", "type": "None"},
        "reload_location_matches": True,
        "selection_bc_production_request": {"flag_consumed": True, "send_marker_seen": True},
        "leave_b_production_request": {"flag_consumed": True, "send_marker_seen": True},
        "selection_bc_permission": {"permission": "ManageMap", "explicit_rejection": False},
        "transition_signal_seen": True,
        "bc_round_started": True,
        "client_reload_ingame": {"ingame": 1},
        "client_bc_ingame": {"ingame": 1},
        "client_reload_has_character": True,
        "hard_errors": [],
    }


def valid_payload():
    return {
        "schema": "qyz.g6.station-transition.v1",
        "pass": True,
        "phase1": phase1(),
        "phase2": phase2(),
        "save_receipt": [{"sha256": "a" * 64, "size": 1234}],
    }


class TestG6ReceiptValidator(unittest.TestCase):
    def test_valid_receipt_passes(self):
        self.assertEqual(MOD.validate(valid_payload()), [])

    def test_non_station_b_is_rejected(self):
        p = valid_payload()
        p["phase1"]["destination_ab_location"]["type"] = "None"
        self.assertTrue(any("B is not a station" in e for e in MOD.validate(p)))

    def test_non_station_c_is_allowed(self):
        p = valid_payload()
        p["phase2"]["destination_bc_location"]["type"] = "None"
        self.assertEqual(MOD.validate(p), [])

    def test_onward_c_must_be_distinct(self):
        p = valid_payload()
        p["phase2"]["destination_bc_index"] = 10
        self.assertTrue(any("distinct from A and B" in e for e in MOD.validate(p)))

    def test_b_arrival_requires_real_outpost(self):
        p = valid_payload()
        p["phase1"]["controlled_acceleration"] = "teleportsub end"
        self.assertTrue(any("real B destination outpost" in e for e in MOD.validate(p)))

    def test_second_departure_requires_real_travel_round(self):
        p = valid_payload()
        p["phase2"]["bc_round_started"] = False
        self.assertTrue(any("B->C travel round" in e for e in MOD.validate(p)))

    def test_permission_receipt_is_required(self):
        p = valid_payload()
        p["phase1"]["selection_ab_permission"] = {}
        self.assertTrue(any("permission receipt missing" in e for e in MOD.validate(p)))


if __name__ == "__main__":
    unittest.main()
