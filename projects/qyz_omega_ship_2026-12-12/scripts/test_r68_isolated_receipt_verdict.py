"""Receipt-only regression for the licensed sandbox runner; launches nothing."""
import unittest
from run_r68_isolated_rounds import receipt_verdict


class ReceiptVerdictTest(unittest.TestCase):
    def test_native_gameplay_is_not_inferred_from_early_or_incomplete_rounds(self):
        passing = dict(
            canonical_ship_loaded=True, licensed_DLC_loaded=True, round_started=True,
            round_ended=True, server_exit=0, hard_errors=[],
            driver="round_end_hook=true\nprobe_output=true",
            result="PASS=true\nDONE=true\n",
        )
        early = "round_end_hook=true\nround_end_before_result=true"
        cases = [
            ({}, "PASS"),
            (dict(timeout_owned_process=True), "HOST_TIMEOUT"),
            (dict(licensed_DLC_loaded=False), "LICENSED_RUNTIME_NOT_CONFIRMED"),
            (dict(round_started=False), "ROUND_NOT_VERIFIED"),
            (dict(driver=early, server_ended_no_players=True, result=""), "EMPTY_CREW_ROUND_ENDED"),
            (dict(driver=early, result="PASS=false\nDONE=true"), "EARLY_ROUND_END"),
            (dict(server_exit=9), "NATIVE_RUNTIME_ERROR"),
            (dict(hard_errors=["collision with staged cache"]), "NATIVE_RUNTIME_ERROR"),
            (dict(result="case1_error=setup\ncase1_target=false\nPASS=false\nDONE=true",
                  driver="probe_output=false"), "PROBE_SETUP_FAILURE"),
            (dict(result="PASS=false\nDONE=true", driver="probe_output=false"), "NATIVE_ASSERTION_FAILED"),
            (dict(result="PASS=true\n"), "PROBE_RESULT_INCOMPLETE"),
            (dict(result="PASS=true\nDONE=true\nPASS=false"), "PROBE_RESULT_INCOMPLETE"),
            (dict(driver="round_end_hook=true"), "PROBE_RESULT_INCOMPLETE"),
        ]
        for update, expected in cases:
            with self.subTest(expected=expected, update=update):
                self.assertEqual(receipt_verdict(dict(passing, **update), "DONE=true"), expected)


if __name__ == "__main__":
    unittest.main()
