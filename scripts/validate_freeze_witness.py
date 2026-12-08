#!/usr/bin/env python3
import json
from pathlib import Path
import sys

ROOT = Path("docs/governance/freeze_witness")
VALID_CLASSES = {f"F{i}" for i in range(8)}
VALID_ATTR = {"UNATTRIBUTED", "SUSPECT", "CAUSAL"}
HISTORICAL_ID = "historical-complete-freeze-2026-12-07"

def fail(msg):
    print(f"ERROR: {msg}")
    return 1

def causal_evidence(doc):
    aba = doc.get("aba") or {}
    stack = doc.get("stack_evidence") or {}
    aba_ok = (
        aba.get("single_change") is True
        and aba.get("a_reproduced") is True
        and aba.get("b_reproduced") is False
        and aba.get("a2_reproduced") is True
    )
    stack_ok = stack.get("captured") is True and stack.get("direct_candidate_path") is True
    return aba_ok or stack_ok

def main():
    if not ROOT.exists():
        return fail(f"missing {ROOT}")
    files = sorted(ROOT.glob("*.json"))
    if not files:
        return fail("no freeze witness JSON files")

    errors = []
    seen = set()
    historical_seen = False

    for path in files:
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"{path}: invalid JSON: {e}")
            continue

        iid = str(doc.get("incident_id") or "").strip()
        if not iid:
            errors.append(f"{path}: missing incident_id")
        elif iid in seen:
            errors.append(f"{path}: duplicate incident_id {iid}")
        seen.add(iid)

        if doc.get("game_version") != "1.15.34.1":
            errors.append(f"{path}: game_version must be 1.15.34.1")
        if doc.get("classification") not in VALID_CLASSES:
            errors.append(f"{path}: invalid classification {doc.get('classification')}")
        attr = doc.get("attribution_status")
        if attr not in VALID_ATTR:
            errors.append(f"{path}: invalid attribution_status {attr}")

        if not str(doc.get("last_progress") or "").strip():
            errors.append(f"{path}: last_progress must be recorded")
        if "aba" not in doc or "stack_evidence" not in doc:
            errors.append(f"{path}: aba and stack_evidence sections are required")

        if attr == "CAUSAL":
            if not str(doc.get("causal_candidate") or "").strip():
                errors.append(f"{path}: CAUSAL requires causal_candidate")
            if not causal_evidence(doc):
                errors.append(f"{path}: CAUSAL requires A/B/A or direct stack/progress evidence")
        elif attr == "UNATTRIBUTED":
            if doc.get("causal_candidate") not in (None, "", "UNKNOWN"):
                errors.append(f"{path}: UNATTRIBUTED cannot name a causal candidate")

        if iid == HISTORICAL_ID:
            historical_seen = True
            if doc.get("classification") != "F0":
                errors.append(f"{path}: historical freeze must remain F0 until stronger evidence exists")
            if attr != "UNATTRIBUTED" and not causal_evidence(doc):
                errors.append(f"{path}: historical freeze cannot be promoted without causal evidence")

    if not historical_seen:
        errors.append(f"missing pinned historical incident {HISTORICAL_ID}")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    print(f"PASS: {len(files)} freeze witness file(s); historical incident remains machine-guarded")
    return 0

if __name__ == "__main__":
    sys.exit(main())
