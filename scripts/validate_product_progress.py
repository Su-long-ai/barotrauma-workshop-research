#!/usr/bin/env python3
import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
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

def git_output(*args):
    p = subprocess.run(["git", *args], text=True, capture_output=True)
    if p.returncode:
        raise ValueError(p.stderr.strip() or ("git failed: " + " ".join(args)))
    return p.stdout.strip()

def state_revision_at(ref):
    text = git_show(ref, STATE)
    if text is None:
        return None
    try:
        return int(json.loads(text).get("product_revision"))
    except Exception:
        return None

def maintenance_streak(base_ref, epoch_sha):
    if not epoch_sha:
        raise ValueError("maintenance_epoch_main_sha is missing")
    try:
        git_output("merge-base", "--is-ancestor", epoch_sha, base_ref)
    except ValueError:
        raise ValueError("maintenance epoch is not an ancestor of the PR base")

    anchor = epoch_sha
    commits = git_output("rev-list", "--first-parent", f"{epoch_sha}..{base_ref}")
    for sha in [x for x in commits.splitlines() if x]:
        current = state_revision_at(sha)
        parent = state_revision_at(sha + "^1")
        if current is not None and (parent is None or current > parent):
            anchor = sha
            break

    count = git_output("rev-list", "--count", "--first-parent", f"{anchor}..{base_ref}")
    return int(count or "0")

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
    return bool(path) and Path(path).is_file()

def composition_tokens(path):
    root = ET.parse(path).getroot()
    tokens = []
    for e in root:
        tag = e.tag.rsplit("}", 1)[-1]
        if tag == "Vanilla":
            tokens.append("V")
        elif tag == "Workshop":
            wid = e.attrib.get("id", "").strip()
            if not wid:
                raise ValueError(f"{path}: Workshop entry missing id")
            tokens.append("W:" + wid)
        elif tag == "Local":
            name = e.attrib.get("name", "").strip()
            if not name:
                raise ValueError(f"{path}: Local entry missing name")
            tokens.append("L:" + name)
        else:
            raise ValueError(f"{path}: unsupported composition entry {tag}")
    return tokens

def registry_token(row):
    if row.get("Kind") == "PRIVATE_SUPPORT":
        title = (row.get("Title") or "").strip()
        return "L:" + title if title else None
    wid = (row.get("WorkshopId") or "").strip()
    return "W:" + wid if wid else None

def support_token(spec):
    kind = (spec.get("kind") or "").lower()
    if kind == "workshop":
        wid = str(spec.get("id") or "").strip()
        if not wid:
            raise ValueError("support_additions Workshop entry missing id")
        return "W:" + wid
    if kind == "local":
        name = str(spec.get("name") or "").strip()
        if not name:
            raise ValueError("support_additions Local entry missing name")
        return "L:" + name
    raise ValueError(f"unsupported support_additions kind: {spec.get('kind')}")

def cumulative_delta_tokens(bid, batches, registry, visiting=None):
    visiting = set() if visiting is None else visiting
    if bid in visiting:
        raise ValueError(f"batch inheritance cycle at {bid}")
    visiting.add(bid)
    b = batches[bid]
    out = set()
    for parent in b.get("inherits_batches") or []:
        if parent not in batches:
            raise ValueError(f"{bid}: unknown inherited batch {parent}")
        if RANK[batches[parent]["stage"]] < RANK["COMPOSED"]:
            raise ValueError(f"{bid}: inherited batch {parent} is not COMPOSED")
        out |= cumulative_delta_tokens(parent, batches, registry, visiting)
    for rid in b.get("registry_ids") or []:
        row = registry.get(rid)
        if row:
            tok = registry_token(row)
            if not tok:
                raise ValueError(f"{bid}: registry candidate has no composable identity {rid}")
            out.add(tok)
    for spec in b.get("support_additions") or []:
        out.add(support_token(spec))
    visiting.remove(bid)
    return out

def validate_composition_scope(target, bid, b, batches, registry):
    errors = []
    baseline_path = target.get("baseline_composition", "")
    candidate_path = (b.get("artifacts") or {}).get("composition", "")
    if not path_exists_in_head(baseline_path):
        return [f"{bid}: missing baseline_composition {baseline_path}"]
    if not path_exists_in_head(candidate_path):
        return [f"{bid}: missing composition {candidate_path}"]
    try:
        baseline = composition_tokens(baseline_path)
        candidate = composition_tokens(candidate_path)
        allowed_delta = cumulative_delta_tokens(bid, batches, registry)
    except ValueError as e:
        return [str(e)]

    if len(candidate) != len(set(candidate)):
        errors.append(f"{bid}: candidate composition contains duplicate package entries")

    baseline_set = set(baseline)
    candidate_set = set(candidate)
    missing_baseline = sorted(baseline_set - candidate_set)
    if missing_baseline:
        errors.append(f"{bid}: candidate removed B0 baseline members: {missing_baseline}")

    # New packages may be inserted, but the proven B0 relative order must stay unchanged.
    retained = [x for x in candidate if x in baseline_set]
    if retained != baseline:
        errors.append(f"{bid}: candidate changed B0 relative load order")

    missing_delta = sorted(allowed_delta - candidate_set)
    if missing_delta:
        errors.append(f"{bid}: composition missing declared batch/support additions: {missing_delta}")

    unexpected = sorted(candidate_set - baseline_set - allowed_delta)
    if unexpected:
        errors.append(f"{bid}: composition contains undeclared product delta: {unexpected}")
    return errors

def require_bound_evidence(bid, kind, evidence_paths, composition_path):
    errors = []
    if not evidence_paths:
        return [f"{bid}: {kind} stage requires evidence"]
    if not path_exists_in_head(composition_path):
        return [f"{bid}: cannot bind {kind} evidence without composition"]
    profile_hash = hashlib.sha256(Path(composition_path).read_bytes()).hexdigest()
    bound = False
    for p in evidence_paths:
        if not path_exists_in_head(p):
            errors.append(f"{bid}: missing {kind} evidence path {p}")
            continue
        text = Path(p).read_text(encoding="utf-8", errors="replace")
        if profile_hash in text:
            bound = True
    if not bound:
        errors.append(f"{bid}: no {kind} evidence is bound to composition sha256 {profile_hash}")
    return errors

def validate_target(target, registry):
    errors = []
    batches = batches_by_id(target)
    if not batches:
        errors.append("PRODUCT_TARGET must contain at least one batch")
    if not path_exists_in_head(target.get("baseline_composition", "")):
        errors.append("PRODUCT_TARGET baseline_composition is missing")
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
        composition = art.get("composition", "")
        if RANK[stage] >= RANK["COMPOSED"]:
            errors.extend(validate_composition_scope(target, bid, b, batches, registry))

        if RANK[stage] >= RANK["RUNTIME_PASS"]:
            errors.extend(require_bound_evidence(
                bid, "runtime", art.get("runtime_evidence") or [], composition))
        if RANK[stage] >= RANK["CLIENT_PASS"]:
            errors.extend(require_bound_evidence(
                bid, "client", art.get("client_evidence") or [], composition))

        if stage == "READY":
            for parent in b.get("inherits_batches") or []:
                if parent in batches and batches[parent]["stage"] != "READY":
                    errors.append(f"{bid}: READY requires inherited batch {parent} READY")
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

def classify_b0_release_progress(base_registry, head_registry):
    """Return real B0 release-gate closures and reject ways to hide regressions."""
    progress = []
    for rid, head in head_registry.items():
        base = base_registry.get(rid)
        if not base or base.get("ReleaseRole") != "B0_ACTIVE" or head.get("ReleaseRole") != "B0_ACTIVE":
            continue

        base_required = [x for x in base.get("RequiredServerGates", "").split("|") if x]
        head_required = [x for x in head.get("RequiredServerGates", "").split("|") if x]
        if base_required != head_required:
            raise ValueError(
                f"{rid}: B0 RequiredServerGates changed {base_required} -> {head_required}; "
                "change the release contract explicitly instead of counting it as product progress"
            )

        for gate in head_required:
            col = GATE_COL.get(gate)
            if not col:
                raise ValueError(f"{rid}: unknown required B0 gate {gate}")
            before, after = base.get(col), head.get(col)
            if before in PASS and after not in PASS:
                raise ValueError(f"{rid}: B0 {gate} regression {before} -> {after}")
            if before not in PASS and after in PASS:
                progress.append((rid, gate, before, after))

        if base.get("ClientRequired") == "YES" and head.get("ClientRequired") != "YES":
            raise ValueError(
                f"{rid}: mandatory B0 ClientGate was weakened "
                f"{base.get('ClientRequired')} -> {head.get('ClientRequired')}"
            )
        if head.get("ClientRequired") == "YES":
            before, after = base.get("ClientGate"), head.get("ClientGate")
            if before in PASS and after not in PASS:
                raise ValueError(f"{rid}: B0 ClientGate regression {before} -> {after}")
            if before not in PASS and after in PASS:
                progress.append((rid, "ClientGate", before, after))
    return progress


def validate_transition(base_state, head_state, advanced, streak, b0_release_advanced=None):
    b0_release_advanced = b0_release_advanced or []
    errors = []
    max_budget = head_state.get("max_consecutive_maintenance_prs")
    if max_budget != base_state.get("max_consecutive_maintenance_prs"):
        errors.append("max_consecutive_maintenance_prs cannot change in an ordinary PR")
        return errors
    br = base_state.get("product_revision")
    hr = head_state.get("product_revision")
    if advanced:
        if hr != br + 1:
            errors.append(f"product delta must increment product_revision exactly once ({br} -> {br + 1})")
    elif b0_release_advanced:
        if hr != br:
            errors.append("B0 release-gate closure must not increment the separate B1 product_revision")
    else:
        if hr != br:
            errors.append("maintenance PR cannot increment product_revision")
        if streak >= max_budget:
            errors.append(
                f"maintenance budget exhausted: {streak} consecutive maintenance merges since the last product revision; "
                "next merge must advance a product batch or close a canonical B0 release blocker"
            )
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
    base_registry_text = git_show(args.base_ref, REGISTRY)
    if base_state_text is None or base_target_text is None or base_registry_text is None:
        if head_state.get("product_revision", 0) < 1:
            return fail("bootstrap must include a real composed product delta")
        print("PASS: product-progress gate bootstrap with product delta")
        return 0

    try:
        base_state = load_json_text(base_state_text, "base state")
        base_target = load_json_text(base_target_text, "base target")
        base_registry = load_registry(base_registry_text)
        advanced = classify(base_target, head_target)
        b0_release_advanced = classify_b0_release_progress(base_registry, registry)
        streak = maintenance_streak(args.base_ref, head_state.get("maintenance_epoch_main_sha"))
        errors = validate_transition(base_state, head_state, advanced, streak, b0_release_advanced)
    except ValueError as e:
        return fail(str(e))

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1
    if advanced:
        print("PASS: PRODUCT_DELTA", json.dumps(advanced, ensure_ascii=False))
    elif b0_release_advanced:
        print("PASS: B0_RELEASE_DELTA", json.dumps(b0_release_advanced, ensure_ascii=False))
    else:
        print("PASS: MAINTENANCE; prior consecutive maintenance merges", streak)
    return 0

if __name__ == "__main__":
    sys.exit(main())
