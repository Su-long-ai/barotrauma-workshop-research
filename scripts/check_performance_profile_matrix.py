#!/usr/bin/env python3
import argparse
import json
import pathlib
import subprocess
import sys

DEFAULT_PROFILES = ("CORE", "FULL", "COMBAT", "FLEET")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--generated-dir", required=True)
    ap.add_argument("--policy", default="projects/performance_freeze_2026-12-08/PERFORMANCE_COMPOSITION_POLICY_V1.json")
    ap.add_argument("--checker", default="scripts/check_performance_profile_composition.py")
    ap.add_argument("--out", required=True)
    ap.add_argument("--profiles", nargs="*", default=list(DEFAULT_PROFILES))
    args = ap.parse_args()

    generated = pathlib.Path(args.generated_dir)
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows = {}
    failures = []
    for name in args.profiles:
        profile = generated / f"{name}.xml"
        result_path = out_path.parent / f"{name}.json"
        if not profile.exists():
            rows[name] = {"pass": False, "failures": ["profile missing"], "profile": str(profile)}
            failures.append(f"{name}: profile missing")
            continue

        proc = subprocess.run(
            [
                sys.executable, args.checker,
                "--profile", str(profile),
                "--policy", args.policy,
                "--out", str(result_path),
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        try:
            row = json.loads(result_path.read_text(encoding="utf-8-sig"))
        except Exception:
            row = {"pass": False, "failures": ["checker produced no readable result"], "output": proc.stdout[-4000:]}
        rows[name] = row
        if proc.returncode != 0 or not row.get("pass"):
            failures.append(f"{name}: " + "; ".join(row.get("failures") or [f"checker rc={proc.returncode}"]))

    result = {
        "schema_version": 1,
        "policy": "performance-default-profile-matrix-v1",
        "profiles": list(args.profiles),
        "pass": not failures,
        "failures": failures,
        "results": rows,
    }
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
