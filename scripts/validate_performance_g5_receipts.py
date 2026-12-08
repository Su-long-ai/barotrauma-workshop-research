#!/usr/bin/env python3
import csv
import json
from pathlib import Path
import sys

REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
ROOT = Path("docs/governance/performance_g5_receipts")
PASS = {"PASS_EXACT", "PASS_PROFILE"}

def main():
    with REGISTRY.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("PrimaryRoute") == "performance"]

    receipts = []
    errors = []
    for p in sorted(ROOT.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            receipts.append((p,d))
        except Exception as e:
            errors.append(f"{p}: invalid JSON: {e}")

    by_candidate = {}
    for p,d in receipts:
        if d.get("status") not in PASS:
            errors.append(f"{p}: status must be PASS_EXACT or PASS_PROFILE")
            continue
        if d.get("game_version") != "1.15.34.1":
            errors.append(f"{p}: wrong game version")
        if not d.get("profile_sha256"):
            errors.append(f"{p}: missing profile_sha256")
        if d.get("second_process_reload") is not True:
            errors.append(f"{p}: second-process reload not proven")
        if d.get("same_archived_save_bytes_reopened") is not True:
            errors.append(f"{p}: same archived save bytes not proven")
        if d.get("material_errors") not in ([], None):
            errors.append(f"{p}: material errors present")
        ships = d.get("ships") or []
        if not ships:
            errors.append(f"{p}: no ship/save persistence witness")
        for s in ships:
            if not s.get("same_save_readback_sha256"):
                errors.append(f"{p}: missing save readback hash for {s.get('ship')}")
            if s.get("native_ship_identity_verified") is not True:
                errors.append(f"{p}: ship identity not verified for {s.get('ship')}")
        for rid in d.get("candidate_registry_ids", []):
            by_candidate.setdefault(rid, []).append((p,d))

    for r in rows:
        if r.get("G5_Campaign") in PASS and r["RegistryId"] not in by_candidate:
            errors.append(f"{r['RegistryId']}: registry claims G5 {r['G5_Campaign']} without performance G5 receipt")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    pending=[r["RegistryId"] for r in rows if r.get("G5_Campaign")=="PENDING"]
    print(f"PASS: {len(receipts)} performance G5 receipt(s); pending={len(pending)}")
    if pending:
        print("PENDING:", ",".join(pending))
    return 0

if __name__ == "__main__":
    sys.exit(main())
