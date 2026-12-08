#!/usr/bin/env python3
import csv
import json
from pathlib import Path
import sys

REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
ROOT = Path("docs/governance/performance_g6_receipts")
PASS_STATES = {"PASS_EXACT", "PASS_PROFILE"}

def load_registry():
    with REGISTRY.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def validate_receipt(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    errors = []
    if d.get("status") != "PASS":
        return errors
    req = [
        "receipt_id","game_version","profile_sha256","content_order_sha256",
        "origin_a","station_b","station_c","candidate_registry_ids",
        "save_after_b","reload","resource_samples","material_errors",
        "responsive_barriers","state_preservation"
    ]
    for k in req:
        if k not in d:
            errors.append(f"{path}: missing {k}")
    if d.get("game_version") != "1.15.34.1":
        errors.append(f"{path}: wrong game version")
    if d.get("first_travel_round_started") is not True:
        errors.append(f"{path}: first travel Round started not proven")
    if d.get("arrived_station_b") is not True:
        errors.append(f"{path}: station B arrival not proven")
    if d.get("reload", {}).get("second_process") is not True:
        errors.append(f"{path}: second-process reload not proven")
    if d.get("reload", {}).get("same_save_hash") is not True:
        errors.append(f"{path}: same archived save hash not proven")
    if d.get("second_travel_round_started") is not True:
        errors.append(f"{path}: second travel Round started not proven")
    if d.get("arrived_station_c") is not True:
        errors.append(f"{path}: station C arrival not proven")
    if d.get("material_errors") not in ([], None):
        errors.append(f"{path}: material errors present")
    if d.get("responsive_barriers") is not True:
        errors.append(f"{path}: process responsiveness not proven")
    sp = d.get("state_preservation") or {}
    if not all(sp.get(k) is True for k in ("campaign","vessel","mission_economy_reputation_inventory")):
        errors.append(f"{path}: state preservation incomplete")
    samples = d.get("resource_samples") or []
    if len(samples) < 3:
        errors.append(f"{path}: need >=3 resource samples")
    else:
        for s in samples:
            for k in ("phase","threads","working_set_bytes"):
                if k not in s:
                    errors.append(f"{path}: resource sample missing {k}")
    if d.get("unexplained_thread_or_task_growth") is not False:
        errors.append(f"{path}: unexplained thread/task growth not cleared")
    return errors

def main():
    rows = load_registry()
    perf = [r for r in rows if r.get("PrimaryRoute") == "performance"]
    receipts = []
    if ROOT.exists():
        receipts = sorted(p for p in ROOT.glob("*.json") if not p.name.startswith("_"))
    parsed = []
    errors = []
    for p in receipts:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            parsed.append((p,d))
            errors.extend(validate_receipt(p))
        except Exception as e:
            errors.append(f"{p}: invalid JSON: {e}")

    by_candidate = {}
    for p,d in parsed:
        if d.get("status") != "PASS":
            continue
        for rid in d.get("candidate_registry_ids", []):
            by_candidate.setdefault(rid, []).append(p)

    for r in perf:
        if r.get("G6_StationTransition") in PASS_STATES:
            rid = r["RegistryId"]
            if rid not in by_candidate:
                errors.append(f"{rid}: registry claims G6 pass but no passing performance receipt exists")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    pending = [r["RegistryId"] for r in perf if r.get("G6_StationTransition") == "PENDING"]
    print(f"PASS: {len(receipts)} performance G6 receipt file(s); pending={len(pending)}")
    if pending:
        print("PENDING:", ",".join(pending))
    return 0

if __name__ == "__main__":
    sys.exit(main())
