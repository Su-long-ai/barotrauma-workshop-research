#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path

SCHEMA="qyz.performance.server-sp1-heavy-vessel.v1"
MIN_DURATION_S=120.0
MAX_INTERVAL_S=2.0
MIN_ATTEMPTS=50
MIN_SUCCESSES=30
MIN_P99_PRIMARY_SAMPLES=100
ABS_P95_MS=50.0
ABS_P99_MS=100.0
REL_P95=2.0
REL_P99=2.5
MAX_RTT_MS=500.0
MAX_OVER_250=1
PASS_STATES={True}

def validate_document(doc, expected_composition=None, expected_candidate=None, expected_game_version=None):
    errors=[]
    def chk(v,code):
        if not v: errors.append(code)
    chk(doc.get("schema")==SCHEMA,"SCHEMA")
    if expected_composition is not None:
        chk(doc.get("composition_sha256")==expected_composition,"COMPOSITION_HASH")
    if expected_game_version is not None:
        chk(doc.get("game_version")==expected_game_version,"GAME_VERSION")
    ref=doc.get("reference")
    cand=doc.get("candidate")
    if not isinstance(ref,dict):
        errors.append("REFERENCE_SHAPE")
        ref={}
    if not isinstance(cand,dict):
        errors.append("CANDIDATE_SHAPE")
        cand={}
    if expected_candidate is not None:
        chk(cand.get("submarine")==expected_candidate,"CANDIDATE_IDENTITY")
    for label,case in (("REFERENCE",ref),("CANDIDATE",cand)):
        chk(case.get("server_started") is True,f"{label}_SERVER_START")
        chk(case.get("round_started") is True,f"{label}_ROUND_START")
        chk(case.get("identity_confirmed") is True,f"{label}_IDENTITY")
        if expected_game_version is not None:
            chk(case.get("observed_game_version")==expected_game_version,f"{label}_OBSERVED_GAME_VERSION")
        chk(float(case.get("warmup_seconds") or 0)>=15.0,f"{label}_WARMUP")
        chk(float(case.get("measured_seconds") or 0)>=MIN_DURATION_S,f"{label}_DURATION")
        chk(float(case.get("probe_interval_seconds") or 99)<=MAX_INTERVAL_S,f"{label}_INTERVAL")
        s=case.get("responsiveness") or {}
        success=int(s.get("successful_probes") or 0)
        timeouts=int(s.get("timeouts") or 0)
        attempts=success+timeouts
        live=case.get("liveness") or s
        live_success=int(live.get("successful_probes") or 0)
        chk(attempts>=MIN_ATTEMPTS,f"{label}_ATTEMPTS")
        chk(live_success>=MIN_SUCCESSES,f"{label}_PROBES")
        if label=="REFERENCE":
            chk(int(case.get("native_slow_warning_count") or 0)<=2,f"{label}_SLOW_WARNING")
        else:
            ref_slow=int(ref.get("native_slow_warning_count") or 0)
            chk(int(case.get("native_slow_warning_count") or 0)<=max(1,ref_slow*2),f"{label}_SLOW_WARNING")
        chk(not case.get("hard_errors"),f"{label}_HARD_ERRORS")
    # Continuity may use the independent fallback, but latency comparison must remain
    # apples-to-apples on the same primary command. Mixing campaigninfo fallback latency
    # into showseed RTT changes the measured operation and can manufacture a false p99.
    rs=ref.get("responsiveness") or {}
    cs=cand.get("responsiveness") or {}
    rp95=float(rs.get("p95_ms") or math.inf); rp99=float(rs.get("p99_ms") or math.inf)
    cp95=float(cs.get("p95_ms") or math.inf); cp99=float(cs.get("p99_ms") or math.inf)
    r_primary=int(rs.get("successful_probes") or 0); c_primary=int(cs.get("successful_probes") or 0)
    cmax=float(cs.get("max_ms") or math.inf)
    chk(cp95<=max(ABS_P95_MS,rp95*REL_P95),"CANDIDATE_P95")
    # A p99 computed from fewer than 100 primary samples is effectively a max/outlier
    # statistic, while the gate already has explicit max/severe-stall checks. Require
    # enough same-command samples before using p99 as a hard relative-latency gate.
    # Candidate p99 must always be backed by enough same-command samples.
    # If the reference has fewer than 100 primary samples, its empirical p99 is
    # not stable enough for a relative comparison. In that case fall back to
    # the existing absolute 100 ms candidate p99 ceiling, which is stricter
    # than manufacturing a noisy relative allowance from the reference tail.
    chk(c_primary>=MIN_P99_PRIMARY_SAMPLES,"CANDIDATE_P99_SAMPLES")
    p99_mode="RELATIVE_REFERENCE" if r_primary>=MIN_P99_PRIMARY_SAMPLES else "ABSOLUTE_FALLBACK"
    if c_primary>=MIN_P99_PRIMARY_SAMPLES:
        p99_limit=max(ABS_P99_MS,rp99*REL_P99) if p99_mode=="RELATIVE_REFERENCE" else ABS_P99_MS
        chk(cp99<=p99_limit,"CANDIDATE_P99")
    chk(cmax<=MAX_RTT_MS,"CANDIDATE_MAX")
    chk(int(cs.get("over_250ms") or 0)<=MAX_OVER_250,"CANDIDATE_SEVERE_STALLS")
    chk(doc.get("pass") is True,"RECEIPT_PASS")
    return {
        "status":"PASS" if not errors else "FAIL",
        "errors":errors,
        "thresholds":{
            "min_duration_s":MIN_DURATION_S,"max_interval_s":MAX_INTERVAL_S,"min_attempts":MIN_ATTEMPTS,
            "min_successes":MIN_SUCCESSES,"min_candidate_primary_samples_for_p99":MIN_P99_PRIMARY_SAMPLES,
            "reference_p99_mode":p99_mode,
            "reference_primary_samples":r_primary,
            "candidate_primary_samples":c_primary,
            "probe_semantics":"liveness for continuity/success count; primary showseed responsiveness for latency thresholds; absolute p99 fallback when reference primary sample count is insufficient",
            "p95_ms":f"<=max({ABS_P95_MS},reference*{REL_P95})",
            "p99_ms":f"<=max({ABS_P99_MS},reference*{REL_P99})",
            "max_ms":MAX_RTT_MS,"max_over_250ms":MAX_OVER_250,
        }
    }

def main(argv=None):
    ap=argparse.ArgumentParser()
    ap.add_argument("receipt",type=Path)
    ap.add_argument("--composition")
    ap.add_argument("--candidate")
    ap.add_argument("--game-version")
    a=ap.parse_args(argv)
    try: doc=json.loads(a.receipt.read_text(encoding="utf-8-sig"))
    except Exception as e:
        print(json.dumps({"status":"FAIL","errors":[f"MALFORMED:{e}"]}))
        return 2
    out=validate_document(doc,a.composition,a.candidate,a.game_version)
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0 if not out["errors"] else 2
if __name__=="__main__": sys.exit(main())
