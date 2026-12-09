#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path

SCHEMA="qyz.performance.server-sp1-heavy-vessel.v1"
MIN_DURATION_S=120.0
MAX_INTERVAL_S=2.0
MIN_ATTEMPTS=50
MIN_SUCCESSES=30
MAX_REFERENCE_TIMEOUT_RATIO=0.25
TIMEOUT_RELATIVE_MULTIPLIER=1.5
ABS_P95_MS=50.0
ABS_P99_MS=100.0
REL_P95=2.0
REL_P99=2.5
MAX_RTT_MS=500.0
MAX_OVER_250=1
PASS_STATES={True}

def validate_document(doc, expected_composition=None, expected_candidate=None):
    errors=[]
    def chk(v,code):
        if not v: errors.append(code)
    chk(doc.get("schema")==SCHEMA,"SCHEMA")
    if expected_composition is not None:
        chk(doc.get("composition_sha256")==expected_composition,"COMPOSITION_HASH")
    if expected_candidate is not None:
        chk((doc.get("candidate") or {}).get("submarine")==expected_candidate,"CANDIDATE_IDENTITY")
    ref=doc.get("reference") or {}
    cand=doc.get("candidate") or {}
    for label,case in (("REFERENCE",ref),("CANDIDATE",cand)):
        chk(case.get("server_started") is True,f"{label}_SERVER_START")
        chk(case.get("round_started") is True,f"{label}_ROUND_START")
        chk(case.get("identity_confirmed") is True,f"{label}_IDENTITY")
        chk(float(case.get("warmup_seconds") or 0)>=15.0,f"{label}_WARMUP")
        chk(float(case.get("measured_seconds") or 0)>=MIN_DURATION_S,f"{label}_DURATION")
        chk(float(case.get("probe_interval_seconds") or 99)<=MAX_INTERVAL_S,f"{label}_INTERVAL")
        s=case.get("responsiveness") or {}
        success=int(s.get("successful_probes") or 0)
        timeouts=int(s.get("timeouts") or 0)
        attempts=success+timeouts
        chk(attempts>=MIN_ATTEMPTS,f"{label}_ATTEMPTS")
        chk(success>=MIN_SUCCESSES,f"{label}_PROBES")
        ratio=(timeouts/attempts) if attempts else 1.0
        if label=="REFERENCE":
            chk(ratio<=MAX_REFERENCE_TIMEOUT_RATIO,f"{label}_TIMEOUT_RATIO")
            chk(int(case.get("native_slow_warning_count") or 0)<=2,f"{label}_SLOW_WARNING")
        else:
            rs=ref.get("responsiveness") or {}
            r_success=int(rs.get("successful_probes") or 0); r_timeouts=int(rs.get("timeouts") or 0)
            r_attempts=r_success+r_timeouts
            r_ratio=(r_timeouts/r_attempts) if r_attempts else 1.0
            chk(ratio<=max(MAX_REFERENCE_TIMEOUT_RATIO,r_ratio*TIMEOUT_RELATIVE_MULTIPLIER),f"{label}_TIMEOUT_RATIO")
            ref_slow=int(ref.get("native_slow_warning_count") or 0)
            chk(int(case.get("native_slow_warning_count") or 0)<=max(1,ref_slow*2),f"{label}_SLOW_WARNING")
        chk(not case.get("hard_errors"),f"{label}_HARD_ERRORS")
    rs=ref.get("responsiveness") or {}
    cs=cand.get("responsiveness") or {}
    rp95=float(rs.get("p95_ms") or math.inf); rp99=float(rs.get("p99_ms") or math.inf)
    cp95=float(cs.get("p95_ms") or math.inf); cp99=float(cs.get("p99_ms") or math.inf)
    cmax=float(cs.get("max_ms") or math.inf)
    chk(cp95<=max(ABS_P95_MS,rp95*REL_P95),"CANDIDATE_P95")
    chk(cp99<=max(ABS_P99_MS,rp99*REL_P99),"CANDIDATE_P99")
    chk(cmax<=MAX_RTT_MS,"CANDIDATE_MAX")
    chk(int(cs.get("over_250ms") or 0)<=MAX_OVER_250,"CANDIDATE_SEVERE_STALLS")
    chk(doc.get("pass") is True,"RECEIPT_PASS")
    return {
        "status":"PASS" if not errors else "FAIL",
        "errors":errors,
        "thresholds":{
            "min_duration_s":MIN_DURATION_S,"max_interval_s":MAX_INTERVAL_S,"min_attempts":MIN_ATTEMPTS,
            "min_successes":MIN_SUCCESSES,"max_reference_timeout_ratio":MAX_REFERENCE_TIMEOUT_RATIO,
            "candidate_timeout_ratio":f"<=max({MAX_REFERENCE_TIMEOUT_RATIO},reference*{TIMEOUT_RELATIVE_MULTIPLIER})",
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
    a=ap.parse_args(argv)
    try: doc=json.loads(a.receipt.read_text(encoding="utf-8-sig"))
    except Exception as e:
        print(json.dumps({"status":"FAIL","errors":[f"MALFORMED:{e}"]}))
        return 2
    out=validate_document(doc,a.composition,a.candidate)
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0 if not out["errors"] else 2
if __name__=="__main__": sys.exit(main())
