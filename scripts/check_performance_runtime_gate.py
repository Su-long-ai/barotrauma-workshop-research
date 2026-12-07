#!/usr/bin/env python3
import argparse
import json
import pathlib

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

    main_ready = not failures and all(
        next((c["ok"] for c in checks if c["check"]==f"runtime.{k}.clean_load"),False)
        for k in ("C00_FRAMEWORK","C01_REBOUND","C02_ENHANCED_LOADING","C06_MAIN_TRIO_LOAD")
    ) and all(
        next((c["ok"] for c in checks if c["check"]==f"transition.{k}.two_round_cycle"),False)
        for k in ("T00_VANILLA","T01_FRAMEWORK","T02_ENHANCED_LOADING","T03_REBOUND","T04_ENHANCED_REBOUND")
    )

    report={
        "schema_version":1,
        "policy":"performance-runtime-lifecycle-v1",
        "passed":not failures,
        "main_server_lifecycle_ready":main_ready,
        "failures":failures,
        "warnings":warnings,
        "checks":checks,
        "scope_note":"This gate covers exact server compile/load and repeated two-round lifecycle only. It does not clear client rendering, client loading performance, real multiplayer correction behavior, or causality for the prior complete freeze.",
    }
    out=pathlib.Path(args.out)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if not failures else 2

if __name__=="__main__":
    raise SystemExit(main())
