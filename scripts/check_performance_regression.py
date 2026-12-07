#!/usr/bin/env python3
import argparse
import json
import pathlib
import sys

BASELINE = {
    "shadow_culling": {
        "gameversion": "1.15.34.1",
        "zero": ["mapentity_updateall", "item_update", "network"],
    },
    "enhanced_loading": {
        "gameversion": "1.15.34.1",
        "zero": ["mapentity_updateall", "item_update"],
    },
    "rebound_guard": {
        "gameversion": "1.15.34.1",
        "zero": ["mapentity_updateall", "item_update"],
    },
}

def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def package_gameversion(record):
    cps = record.get("contentpackages") or []
    if not cps:
        return None
    return cps[0].get("gameversion")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    root = pathlib.Path(args.dir)
    failures = []
    warnings = []
    checks = []

    vanilla = root / "vanilla_release_1_15_34_1.json"
    if not vanilla.exists():
        failures.append("missing exact vanilla_release_1_15_34_1 audit")
    else:
        data = load(vanilla)
        metas = data.get("metadata_files") or []
        release = None
        for entry in metas:
            d = entry.get("data") or {}
            if d.get("source") == "FakeFishGames/Barotrauma official source":
                release = d
                break
        ok = release and release.get("gameversion") == "1.15.34.1" and release.get("release_commit") == "96009eaeff8668247ee5667aa008f7cd41f6fc3c"
        checks.append({"check": "exact_vanilla_anchor", "ok": bool(ok), "metadata": release})
        if not ok:
            failures.append("vanilla anchor is not exact v1.15.34.1 release commit")

    for label, policy in BASELINE.items():
        path = root / f"{label}.json"
        if not path.exists():
            failures.append(f"{label}: audit JSON missing")
            continue
        data = load(path)
        if data.get("audit_error"):
            failures.append(f"{label}: audit_error={data['audit_error']}")
            continue

        gv = package_gameversion(data)
        gv_ok = gv == policy["gameversion"]
        checks.append({"check": f"{label}.gameversion", "ok": gv_ok, "actual": gv, "expected": policy["gameversion"]})
        if not gv_ok:
            failures.append(f"{label}: gameversion drifted from {policy['gameversion']} to {gv}")

        summary = data.get("summary") or {}
        for target in policy["zero"]:
            actual = int(summary.get(target, 0) or 0)
            ok = actual == 0
            checks.append({"check": f"{label}.{target}_zero", "ok": ok, "actual": actual})
            if not ok:
                failures.append(f"{label}: baseline ownership changed: {target}={actual}")

    io = root / "item_optimizer.json"
    if io.exists():
        data = load(io)
        gv = package_gameversion(data)
        if gv != "1.15.34.1":
            warnings.append(f"item_optimizer remains compatibility-isolated: package gameversion={gv}")
        summary = data.get("summary") or {}
        if int(summary.get("mapentity_updateall", 0) or 0) > 0:
            warnings.append("item_optimizer owns/references MapEntity.UpdateAll; keep isolated")

    nmr = root / "no_more_rubberbanding.json"
    if nmr.exists():
        data = load(nmr)
        gv = package_gameversion(data)
        if gv != "1.15.34.1":
            warnings.append(f"no_more_rubberbanding package gameversion={gv}; keep as alternative until runtime-cleared")

    report = {
        "schema_version": 1,
        "policy": "baseline-static-regression-v1",
        "passed": not failures,
        "failures": failures,
        "warnings": warnings,
        "checks": checks,
    }
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not failures else 2

if __name__ == "__main__":
    raise SystemExit(main())
