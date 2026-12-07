#!/usr/bin/env python3
import argparse
import json
import pathlib
import re

EXPECTED_CLEAN = {
    "C00_FRAMEWORK",
    "C01_REBOUND",
    "C02_ENHANCED_LOADING",
    "C04_NMR",
    "C05_NG_LOGGER_DEFAULT",
    "C06_MAIN_TRIO_LOAD",
}
EXPECTED_INCOMPATIBLE = {"C03_ITEMOPTIMIZER"}
EXPECTED_TRANSITIONS = {
    "T00_VANILLA",
    "T01_FRAMEWORK",
    "T02_ENHANCED_LOADING",
    "T03_REBOUND",
    "T04_ENHANCED_REBOUND",
}

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def rebound_feature_state(lines):
    state=set()
    for raw in lines or []:
        line=re.sub(r"^\\S+Z\\s+","",str(raw)).strip()
        if re.search(r"\\binstalled\\b|not installed",line,re.I):
            state.add(line)
    return state

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root", default="projects/performance_freeze_2026-12-08")
    ap.add_argument("--out", required=True)
    args=ap.parse_args()

    root=pathlib.Path(args.root)
    failures=[]
    warnings=[]
    checks=[]

    runtime_path=root/"runtime_probe_v1"/"RESULT.json"
    if not runtime_path.exists():
        failures.append("runtime_probe_v1/RESULT.json missing")
        runtime={}
    else:
        runtime=read_json(runtime_path)
        profiles=runtime.get("profiles",{})
        for key in sorted(EXPECTED_CLEAN):
            rec=profiles.get(key)
            ok=bool(rec and rec.get("server_started") and rec.get("clean_load"))
            checks.append({"check":f"runtime.{key}.clean_load","ok":ok,"record":rec})
            if not ok: failures.append(f"{key}: expected clean compile/load")
        for key in sorted(EXPECTED_INCOMPATIBLE):
            rec=profiles.get(key)
            observed=bool(rec and rec.get("server_started") and not rec.get("clean_load") and int(rec.get("csharp_compile_error_count",0) or 0)>0)
            checks.append({"check":f"runtime.{key}.expected_incompatibility","ok":observed,"record":rec})
            if not observed:
                warnings.append(f"{key}: expected incompatibility signature changed; re-audit before promotion/rejection")

    transition_path=root/"round_transition_v1"/"RESULT.json"
    if not transition_path.exists():
        failures.append("round_transition_v1/RESULT.json missing")
        transition={}
    else:
        transition=read_json(transition_path)
        control=bool(transition.get("control_pass"))
        checks.append({"check":"transition.control_pass","ok":control})
        if not control:
            failures.append("T00 vanilla PTY transition control failed; mod transition conclusions are invalid")
        profiles=transition.get("profiles",{})
        if control:
            for key in sorted(EXPECTED_TRANSITIONS):
                rec=profiles.get(key)
                ok=bool(rec and not rec.get("skipped") and rec.get("transition_ok"))
                checks.append({"check":f"transition.{key}.two_round_cycle","ok":ok,"record":rec})
                if not ok: failures.append(f"{key}: repeated StartRound/EndRound gate failed")

    full_path=root/"full_rebound_lifecycle_v1"/"RESULT.json"
    full_ready=False
    full_feature_equal=False
    if not full_path.exists():
        failures.append("full_rebound_lifecycle_v1/RESULT.json missing")
    else:
        full=read_json(full_path)
        full_ready=bool(
            full.get("pass") and full.get("transition_ok") and full.get("rebound_report_present")
            and int(full.get("round_started_count",0) or 0)==2
            and int(full.get("round_ended_count",0) or 0)==2
            and int(full.get("no_level_after_end_count",0) or 0)>=2
            and not full.get("material_errors")
            and not full.get("probe_error")
        )
        checks.append({"check":"full.two_round_rebound_lifecycle","ok":full_ready,
                       "record":{"profile":full.get("profile"),"profile_sha256":full.get("profile_sha256"),
                                 "round_started_count":full.get("round_started_count"),
                                 "round_ended_count":full.get("round_ended_count"),
                                 "no_level_after_end_count":full.get("no_level_after_end_count"),
                                 "installed_count":len(full.get("rebound_installed_lines",[])),
                                 "fallback_count":len(full.get("rebound_fallback_lines",[]))}})
        if not full_ready:
            failures.append("FULL: repeated lifecycle / Rebound report gate failed")

        c06_path=root/"runtime_probe_v1"/"C06_MAIN_TRIO_LOAD.json"
        if c06_path.exists():
            c06=read_json(c06_path)
            c06_state=rebound_feature_state(c06.get("rebound_report_lines",[]))
            full_state=rebound_feature_state(full.get("rebound_report_lines",[]))
            full_feature_equal=bool(c06_state and full_state and c06_state==full_state)
            checks.append({
                "check":"full.rebound_feature_state_matches_C06",
                "ok":full_feature_equal,
                "record":{
                    "c06_state_count":len(c06_state),
                    "full_state_count":len(full_state),
                    "only_c06":sorted(c06_state-full_state),
                    "only_full":sorted(full_state-c06_state),
                }
            })
            if not full_feature_equal:
                failures.append("FULL: Rebound installed/fallback feature state differs from C06")
        else:
            failures.append("runtime_probe_v1/C06_MAIN_TRIO_LOAD.json missing for FULL feature comparison")

    main_ready = not failures and all(
        next((c["ok"] for c in checks if c["check"]==f"runtime.{k}.clean_load"),False)
        for k in ("C00_FRAMEWORK","C01_REBOUND","C02_ENHANCED_LOADING","C06_MAIN_TRIO_LOAD")
    ) and all(
        next((c["ok"] for c in checks if c["check"]==f"transition.{k}.two_round_cycle"),False)
        for k in ("T00_VANILLA","T01_FRAMEWORK","T02_ENHANCED_LOADING","T03_REBOUND","T04_ENHANCED_REBOUND")
    )

    full_stack_ready=bool(full_ready and full_feature_equal and not failures)

    report={
        "schema_version":2,
        "policy":"performance-runtime-lifecycle-v2",
        "passed":not failures,
        "main_server_lifecycle_ready":main_ready,
        "full_stack_server_lifecycle_ready":full_stack_ready,
        "failures":failures,
        "warnings":warnings,
        "checks":checks,
        "scope_note":"This gate covers exact server compile/load, isolated repeated two-round lifecycle, actual FULL repeated lifecycle, and FULL-vs-C06 Rebound installed/fallback feature-state equality. It does not clear client rendering, client loading performance, real multiplayer correction behavior, generation semantic equivalence, or causality for the prior complete freeze.",
    }
    out=pathlib.Path(args.out)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if not failures else 2

if __name__=="__main__":
    raise SystemExit(main())
