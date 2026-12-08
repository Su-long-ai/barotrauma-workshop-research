#!/usr/bin/env python3
import argparse
import csv
import io
import json
import subprocess
import sys
from pathlib import Path

STATE = "docs/governance/PRODUCT_PROGRESS_STATE.json"
TARGET = "docs/governance/PRODUCT_TARGET.json"
REGISTRY = "docs/governance/GLOBAL_MOD_REGISTRY.csv"
STAGES = ["SELECTED", "COMPOSED", "RUNTIME_PASS", "CLIENT_PASS", "READY"]
RANK = {name: i for i, name in enumerate(STAGES)}
PASS = {"PASS_EXACT", "PASS_PROFILE", "NOT_REQUIRED"}
GATE_COL = {
    "G0": "G0_Package", "G1": "G1_Load", "G2": "G2_Round", "G3": "G3_Content",
    "G4": "G4_Behavior", "G5": "G5_Campaign", "G6": "G6_StationTransition",
    "G7": "G7_Lifecycle", "G8": "G8_FinalComposition",
}

def fail(msg):
    print("ERROR:", msg)
    return 1

def git_show(ref, path):
    p = subprocess.run(["git", "show", f"{ref}:{path}"], text=True, capture_output=True)
    if p.returncode:
        return None
    return p.stdout

def load_json_text(text, label):
    try:
        return json.loads(text)
    except Exception as e:
        raise ValueError(f"{label}: invalid JSON: {e}")

def load_registry(text):
    return {r["RegistryId"]: r for r in csv.DictReader(io.StringIO(text))}

def batches_by_id(target):
    out = {}
    for b in target.get("batches", []):
        bid = b.get("id")
        if not bid or bid in out:
            raise ValueError("PRODUCT_TARGET has missing/duplicate batch id")
        if b.get("stage") not in RANK:
            raise ValueError(f"{bid}: invalid stage {b.get('stage')}")
        out[bid] = b
    return out

def path_exists_in_head(path):
    return bool(path) and Path(path).exists()

def validate_target(target, registry):
    errors = []
    batches = batches_by_id(target)
    if not batches:
        errors.append("PRODUCT_TARGET must contain at least one batch")
    seen = set()
    for bid, b in batches.items():
        ids = b.get("registry_ids") or []
        if not ids:
            errors.append(f"{bid}: empty registry_ids")
        for rid in ids:
            if rid in seen:
                errors.append(f"{bid}: registry id reused across target batches: {rid}")
            seen.add(rid)
            row = registry.get(rid)
            if row is None:
                errors.append(f"{bid}: registry id missing from GLOBAL_MOD_REGISTRY: {rid}")
            elif row.get("ReleaseRole") != "NOT_RELEASED":
                errors.append(f"{bid}: next-product candidate must not already be B0 release content: {rid}")
        stage = b["stage"]
        art = b.get("artifacts") or {}
        if RANK[stage] >= RANK["COMPOSED"]:
            p = art.get("composition", "")
            if not path_exists_in_head(p):
                errors.append(f"{bid}: {stage} requires an existing composition artifact")
        if RANK[stage] >= RANK["RUNTIME_PASS"] and not (art.get("runtime_evidence") or []):
            errors.append(f"{bid}: {stage} requires runtime_evidence")
        if RANK[stage] >= RANK["CLIENT_PASS"] and not (art.get("client_evidence") or []):
            errors.append(f"{bid}: {stage} requires client_evidence")
        if stage == "READY":
            for rid in ids:
                row = registry.get(rid)
                if not row:
                    continue
                for g in [x for x in row.get("RequiredServerGates", "").split("|") if x]:
                    col = GATE_COL.get(g)
                    if not col or row.get(col) not in PASS:
                        errors.append(f"{bid}: READY candidate {rid} still lacks required {g}")
                if row.get("ClientRequired") == "YES" and row.get("ClientGate") not in PASS:
                    errors.append(f"{bid}: READY candidate {rid} still lacks ClientGate")
    return errors

def classify(base_target, head_target):
    old = batches_by_id(base_target)
    new = batches_by_id(head_target)
    advanced = []
    for bid, nb in new.items():
        if bid not in old:
            # Merely adding a SELECTED idea is planning, not product progress.
            if RANK[nb["stage"]] >= RANK["COMPOSED"]:
                advanced.append((bid, None, nb["stage"]))
            continue
        ob = old[bid]
        if RANK[nb["stage"]] < RANK[ob["stage"]]:
            raise ValueError(f"{bid}: stage regression {ob['stage']} -> {nb['stage']}")
        if RANK[nb["stage"]] > RANK[ob["stage"]]:
            advanced.append((bid, ob["stage"], nb["stage"]))
    for bid in old:
        if bid not in new:
            raise ValueError(f"{bid}: deleting a target batch is not product progress; replace it explicitly")
    return advanced

def validate_transition(base_state, head_state, advanced):
    errors = []
    max_budget = head_state.get("max_consecutive_maintenance_prs")
    if max_budget != base_state.get("max_consecutive_maintenance_prs"):
        errors.append("max_consecutive_maintenance_prs cannot change in an ordinary PR")
        return errors
    br = base_state.get("product_revision")
    hr = head_state.get("product_revision")
    bb = base_state.get("maintenance_budget_remaining")
    hb = head_state.get("maintenance_budget_remaining")
    if advanced:
        if hr != br + 1:
            errors.append(f"product delta must increment product_revision exactly once ({br} -> {br + 1})")
        if hb != max_budget:
            errors.append(f"product delta must reset maintenance budget to {max_budget}")
    else:
        if hr != br:
            errors.append("maintenance PR cannot increment product_revision")
        if bb <= 0:
            errors.append("maintenance budget exhausted: next merge must advance a product batch")
        elif hb != bb - 1:
            errors.append(f"maintenance PR must decrement budget exactly once ({bb} -> {bb - 1})")
    return errors

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-ref", required=True)
    ap.add_argument("--head-ref", default="HEAD")
    args = ap.parse_args()

    head_state_text = git_show(args.head_ref, STATE)
    head_target_text = git_show(args.head_ref, TARGET)
    head_registry_text = git_show(args.head_ref, REGISTRY)
    if not all([head_state_text, head_target_text, head_registry_text]):
        return fail("head is missing product-progress state/target/registry")

    try:
        head_state = load_json_text(head_state_text, "head state")
        head_target = load_json_text(head_target_text, "head target")
        registry = load_registry(head_registry_text)
        errors = validate_target(head_target, registry)
    except ValueError as e:
        return fail(str(e))
    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    base_state_text = git_show(args.base_ref, STATE)
    base_target_text = git_show(args.base_ref, TARGET)
    if base_state_text is None or base_target_text is None:
        # Bootstrap installation of this gate.
        if head_state.get("maintenance_budget_remaining") != head_state.get("max_consecutive_maintenance_prs"):
            return fail("bootstrap must start with a full maintenance budget")
        print("PASS: product-progress gate bootstrap")
        return 0

    try:
        base_state = load_json_text(base_state_text, "base state")
        base_target = load_json_text(base_target_text, "base target")
        advanced = classify(base_target, head_target)
        errors = validate_transition(base_state, head_state, advanced)
    except ValueError as e:
        return fail(str(e))

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1
    if advanced:
        print("PASS: PRODUCT_DELTA", json.dumps(advanced, ensure_ascii=False))
    else:
        print("PASS: MAINTENANCE; remaining budget", head_state["maintenance_budget_remaining"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
