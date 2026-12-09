import json, tempfile, unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import validate_heavy_vessel_perf_receipt as v

def case(name,p95,p99,maxv,over250=0):
    return {
        "submarine":name,"server_started":True,"round_started":True,"identity_confirmed":True,
        "warmup_seconds":15.0,"measured_seconds":120.0,"probe_interval_seconds":0.5,
        "responsiveness":{"successful_probes":180,"timeouts":60,"p50_ms":10.0,"p95_ms":p95,
                          "p99_ms":p99,"max_ms":maxv,"over_250ms":over250},
        "native_slow_warning_count":0,"hard_errors":[]
    }

class TestSP1Receipt(unittest.TestCase):
    def good(self):
        return {"schema":v.SCHEMA,"composition_sha256":"a"*64,
                "reference":case("Bastion F 1.06",20,30,50),
                "candidate":case("海夜曲护航型无人机母舰",35,70,120),
                "pass":True}
    def test_good(self):
        r=v.validate_document(self.good(),"a"*64,"海夜曲护航型无人机母舰")
        self.assertEqual(r["errors"],[])
    def test_slow_warning_fails(self):
        d=self.good(); d["candidate"]["native_slow_warning_count"]=2
        self.assertIn("CANDIDATE_SLOW_WARNING",v.validate_document(d)["errors"])
    def test_single_candidate_slow_warning_is_tolerated_on_noisy_runner(self):
        d=self.good(); d["candidate"]["native_slow_warning_count"]=1
        self.assertNotIn("CANDIDATE_SLOW_WARNING",v.validate_document(d)["errors"])
    def test_reference_too_slow_invalidates_runner(self):
        d=self.good(); d["reference"]["native_slow_warning_count"]=3
        self.assertIn("REFERENCE_SLOW_WARNING",v.validate_document(d)["errors"])
    def test_p99_requires_enough_candidate_primary_samples(self):
        d=self.good()
        d["reference"]["responsiveness"]["successful_probes"]=99
        d["candidate"]["responsiveness"]["successful_probes"]=99
        r=v.validate_document(d)
        self.assertNotIn("REFERENCE_P99_SAMPLES",r["errors"])
        self.assertIn("CANDIDATE_P99_SAMPLES",r["errors"])

    def test_sparse_reference_uses_stricter_absolute_p99_fallback(self):
        d=self.good()
        d["reference"]["responsiveness"].update({"successful_probes":88,"p99_ms":71.23})
        d["candidate"]["responsiveness"].update({"successful_probes":176,"p99_ms":62.16})
        r=v.validate_document(d)
        self.assertEqual(r["errors"],[])
        self.assertEqual(r["thresholds"]["reference_p99_mode"],"ABSOLUTE_FALLBACK")
        d["candidate"]["responsiveness"]["p99_ms"]=100.01
        self.assertIn("CANDIDATE_P99",v.validate_document(d)["errors"])

    def test_p99_regression_fails(self):
        d=self.good(); d["candidate"]["responsiveness"]["p99_ms"]=150
        self.assertIn("CANDIDATE_P99",v.validate_document(d)["errors"])
    def test_severe_stalls_fail(self):
        d=self.good(); d["candidate"]["responsiveness"]["over_250ms"]=2
        self.assertIn("CANDIDATE_SEVERE_STALLS",v.validate_document(d)["errors"])
    def test_missing_duration_fails(self):
        d=self.good(); d["candidate"]["measured_seconds"]=60
        self.assertIn("CANDIDATE_DURATION",v.validate_document(d)["errors"])
    def test_console_barrier_misses_do_not_define_simulation_failure(self):
        d=self.good()
        d["reference"]["responsiveness"]["successful_probes"]=42
        d["reference"]["responsiveness"]["timeouts"]=18
        d["candidate"]["responsiveness"]["successful_probes"]=40
        d["candidate"]["responsiveness"]["timeouts"]=20
        r=v.validate_document(d)
        self.assertNotIn("REFERENCE_TIMEOUT_RATIO",r["errors"])
        self.assertNotIn("CANDIDATE_TIMEOUT_RATIO",r["errors"])
    def test_too_few_successful_probes_invalidates_measurement(self):
        d=self.good(); d["reference"]["responsiveness"]["successful_probes"]=29; d["reference"]["responsiveness"]["timeouts"]=31
        self.assertIn("REFERENCE_PROBES",v.validate_document(d)["errors"])

    def test_paired_liveness_can_rescue_showseed_silence(self):
        d=self.good()
        d["candidate"]["responsiveness"]["successful_probes"]=21
        d["candidate"]["responsiveness"]["timeouts"]=39
        d["candidate"]["liveness"]={
            "successful_probes":55,"primary_successes":21,"fallback_successes":34,"double_timeouts":5,
            "p50_ms":35.0,"p95_ms":60.0,"p99_ms":75.0,"max_ms":90.0,"over_250ms":0
        }
        r=v.validate_document(d)
        self.assertNotIn("CANDIDATE_PROBES",r["errors"])

    def test_fallback_latency_does_not_pollute_primary_latency_distribution(self):
        d=self.good()
        d["reference"]["responsiveness"].update({"successful_probes":23,"timeouts":37,"p95_ms":42.64,"p99_ms":48.48,"max_ms":49.98,"over_250ms":0})
        d["reference"]["liveness"]={
            "successful_probes":52,"primary_successes":23,"fallback_successes":29,"double_timeouts":8,
            "p50_ms":31.12,"p95_ms":41.65,"p99_ms":47.85,"max_ms":49.98,"over_250ms":0
        }
        d["candidate"]["responsiveness"].update({"successful_probes":32,"timeouts":28,"p95_ms":54.17,"p99_ms":54.59,"max_ms":54.67,"over_250ms":0})
        d["candidate"]["liveness"]={
            "successful_probes":52,"primary_successes":32,"fallback_successes":20,"double_timeouts":8,
            "p50_ms":32.07,"p95_ms":54.17,"p99_ms":164.03,"max_ms":277.85,"over_250ms":1
        }
        r=v.validate_document(d)
        self.assertNotIn("CANDIDATE_P99",r["errors"])
        self.assertNotIn("CANDIDATE_MAX",r["errors"])
        self.assertNotIn("CANDIDATE_SEVERE_STALLS",r["errors"])

    def test_paired_liveness_still_fails_real_console_unresponsiveness(self):
        d=self.good()
        d["candidate"]["responsiveness"]["successful_probes"]=21
        d["candidate"]["responsiveness"]["timeouts"]=39
        d["candidate"]["liveness"]={
            "successful_probes":25,"primary_successes":21,"fallback_successes":4,"double_timeouts":35,
            "p50_ms":35.0,"p95_ms":60.0,"p99_ms":75.0,"max_ms":90.0,"over_250ms":0
        }
        self.assertIn("CANDIDATE_PROBES",v.validate_document(d)["errors"])
    def test_observed_game_version_must_match_when_required(self):
        d=self.good()
        d["game_version"]="1.15.38.1"
        d["reference"]["observed_game_version"]="1.15.38.1"
        d["candidate"]["observed_game_version"]="1.15.38.1"
        d["candidate"]["submarine"]="DTV-N"
        self.assertEqual(v.validate_document(d,"a"*64,"DTV-N","1.15.38.1")["errors"],[])
        d["candidate"]["observed_game_version"]="1.15.34.1"
        self.assertIn("CANDIDATE_OBSERVED_GAME_VERSION",v.validate_document(d,"a"*64,"DTV-N","1.15.38.1")["errors"])

    def test_hash_binding_fails(self):
        d=self.good()
        self.assertIn("COMPOSITION_HASH",v.validate_document(d,"b"*64)["errors"])

if __name__=="__main__": unittest.main()
