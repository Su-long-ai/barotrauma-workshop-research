#!/usr/bin/env python3
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

STATE = "docs/governance/PRODUCT_PROGRESS_STATE.json"
TARGET = "docs/governance/PRODUCT_TARGET.json"
REGISTRY = "docs/governance/GLOBAL_MOD_REGISTRY.csv"
PLAN = "docs/governance/PRODUCT_EXECUTION_PLAN.json"
FINAL_STAGES = ["NOT_COMPOSED", "COMPOSED", "RUNTIME_PASS", "CLIENT_PASS", "READY"]
FINAL_RANK = {name: i for i, name in enumerate(FINAL_STAGES)}
STAGES = ["SELECTED", "COMPOSED", "RUNTIME_PASS", "CLIENT_PASS", "READY"]
RANK = {name: i for i, name in enumerate(STAGES)}
PASS = {"PASS_EXACT", "PASS_PROFILE", "NOT_REQUIRED"}
CURATION_POLICY = {
    "candidate_pool": "UNRESTRICTED",
    "curation_mode": "REPLACEMENT_FIRST_WITH_EXCEPTIONS",
    "maintenance_mode": "LOW_CHURN",
    "soft_target_batch_budget": 5,
    "soft_final_workshop_budget": 30,
    "soft_final_local_support_budget": 17,
    "soft_final_non_vanilla_budget": 47,
    "net_workshop_growth_policy": "HIGH_VALUE_EXCEPTION_REQUIRED",
    "large_mod_exception_kind": "HIGH_VALUE_LARGE_MOD",
    "large_mod_exception_min_quality_dimensions": 5,
    "broad_retest_on_unrelated_drift": False,
}
LARGE_MOD_QUALITY = {
    "COVERAGE","DEPTH","MATURITY","CN_READINESS","DEPENDENCY_SIMPLICITY",
    "COMPATIBILITY","PERFORMANCE","MAINTENANCE","UNIQUENESS",
}
GATE_COL = {
    "G0": "G0_Package", "G1": "G1_Load", "G2": "G2_Round", "G3": "G3_Content",
    "G4": "G4_Behavior", "G5": "G5_Campaign", "G6": "G6_StationTransition",
    "G7": "G7_Lifecycle", "G8": "G8_FinalComposition",
}

def fail(msg):
    print("ERROR:", msg)
    return 1

def git_show(ref, path):
    p = subprocess.run(["git", "show", f"{ref}:{path}"], text=True, encoding="utf-8", errors="replace", capture_output=True)
    if p.returncode:
        return None
    return p.stdout

def git_output(*args):
    p = subprocess.run(["git", *args], text=True, encoding="utf-8", errors="replace", capture_output=True)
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

def canonical_digest(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()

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

def direct_baseline_replacements(obj):
    specs = obj.get("baseline_replacements") or []
    if not isinstance(specs, list):
        raise ValueError("baseline_replacements must be a list")
    out = {}
    used_add = set()
    for spec in specs:
        if not isinstance(spec, dict):
            raise ValueError("baseline_replacements entries must be objects")
        remove = str(spec.get("remove") or "").strip()
        raw_add = spec.get("add")
        add = None if raw_add is None or str(raw_add).strip()=="" else str(raw_add).strip()
        if not remove.startswith(("W:","L:")):
            raise ValueError(f"baseline replacement remove token must use W:/L: prefix: {spec!r}")
        if add is not None and not add.startswith(("W:","L:")):
            raise ValueError(f"baseline replacement add token must use W:/L: prefix or null: {spec!r}")
        if add is not None and remove == add:
            raise ValueError(f"baseline replacement must change identity: {remove}")
        if remove in out and out[remove] != add:
            raise ValueError(f"baseline replacement remove token reused: {remove}")
        if add is not None and add in used_add and out.get(remove) != add:
            raise ValueError(f"baseline replacement add token reused: {add}")
        out[remove] = add
        if add is not None:
            used_add.add(add)
    return out

def merge_replacements(dst, src):
    for remove, add in src.items():
        if remove in dst and dst[remove] != add:
            raise ValueError(f"conflicting inherited baseline replacement for {remove}: {dst[remove]} vs {add}")
        if add is not None and add in dst.values() and dst.get(remove) != add:
            raise ValueError(f"baseline replacement target reused by multiple removals: {add}")
        dst[remove] = add
    return dst

def cumulative_baseline_replacements(bid, batches, visiting=None):
    visiting = set() if visiting is None else visiting
    if bid in visiting:
        raise ValueError(f"batch inheritance cycle at {bid}")
    visiting.add(bid)
    out = {}
    b = batches[bid]
    for parent in b.get("inherits_batches") or []:
        if parent not in batches:
            raise ValueError(f"{bid}: unknown inherited batch {parent}")
        merge_replacements(out, cumulative_baseline_replacements(parent, batches, visiting))
    merge_replacements(out, direct_baseline_replacements(b))
    visiting.remove(bid)
    return out

def validate_replaced_baseline(baseline, candidate, replacements, allowed_delta, label):
    errors = []
    baseline_set = set(baseline)
    for remove, add in replacements.items():
        if remove not in baseline_set:
            errors.append(f"{label}: replacement remove token is not in B0 baseline: {remove}")
        if add is not None:
            if add not in allowed_delta:
                errors.append(f"{label}: replacement add token is not a declared product addition: {add}")
            if add in baseline_set and add != remove:
                errors.append(f"{label}: replacement add token already exists in B0 baseline: {add}")
    expected = [mapped for tok in baseline if (mapped := replacements.get(tok, tok)) is not None]
    if len(expected) != len(set(expected)):
        errors.append(f"{label}: replacement mapping creates duplicate baseline identities")
        return errors, expected
    expected_set = set(expected)
    candidate_set = set(candidate)
    missing = sorted(expected_set - candidate_set)
    if missing:
        errors.append(f"{label}: candidate removed B0/replacement members: {missing}")
    retained = [x for x in candidate if x in expected_set]
    if retained != expected:
        errors.append(f"{label}: candidate changed B0/replacement relative load order")
    stale = sorted(set(replacements) & candidate_set)
    if stale:
        errors.append(f"{label}: candidate still contains replaced B0 members: {stale}")
    return errors, expected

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

def declared_product_tokens(target, registry):
    out = set()
    batches = batches_by_id(target)
    for bid in batches:
        b = batches[bid]
        for rid in b.get("registry_ids") or []:
            row = registry.get(rid)
            if row:
                tok = registry_token(row)
                if tok:
                    out.add(tok)
        for spec in b.get("support_additions") or []:
            out.add(support_token(spec))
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

    candidate_set = set(candidate)
    replacements = cumulative_baseline_replacements(bid, batches)
    replacement_errors, expected_baseline = validate_replaced_baseline(
        baseline, candidate, replacements, allowed_delta, bid)
    errors.extend(replacement_errors)
    expected_baseline_set = set(expected_baseline)

    missing_delta = sorted(allowed_delta - candidate_set)
    if missing_delta:
        errors.append(f"{bid}: composition missing declared batch/support additions: {missing_delta}")

    unexpected = sorted(candidate_set - expected_baseline_set - allowed_delta)
    if unexpected:
        errors.append(f"{bid}: composition contains undeclared product delta: {unexpected}")
    return errors

def require_bound_evidence(bid, kind, evidence_paths, composition_path):
    errors = []
    if not evidence_paths:
        return [f"{bid}: {kind} stage requires evidence"]
    if not path_exists_in_head(composition_path):
        return [f"{bid}: cannot bind {kind} evidence without composition"]
    profile_hash = canonical_digest(composition_path)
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

def validate_final_candidate(target, registry, batches):
    errors = []
    final = target.get("final_candidate")
    if not isinstance(final, dict):
        return ["PRODUCT_TARGET must define exactly one final_candidate (B1_FINAL)"]
    if final.get("id") != "B1_FINAL":
        errors.append("final_candidate.id must be B1_FINAL")
    stage = final.get("stage")
    if stage not in FINAL_RANK:
        return errors + [f"B1_FINAL: invalid stage {stage}"]
    included = final.get("included_batches") or []
    expected = set(batches)
    if len(included) != len(set(included)) or set(included) != expected:
        errors.append(
            "B1_FINAL.included_batches must contain every PRODUCT_TARGET batch exactly once; "
            f"expected={sorted(expected)} actual={included}"
        )
    artifacts = final.get("artifacts") or {}
    composition = artifacts.get("composition")
    if FINAL_RANK[stage] == 0:
        if composition or any(artifacts.get(k) for k in ("runtime_evidence", "client_evidence", "g8_evidence")):
            errors.append("B1_FINAL NOT_COMPOSED must not claim composition or runtime/client/G8 evidence")
        return errors

    if not path_exists_in_head(composition):
        errors.append(f"B1_FINAL: missing final composition {composition}")
        return errors
    if any(RANK[batches[bid]["stage"]] < RANK["COMPOSED"] for bid in included if bid in batches):
        errors.append("B1_FINAL composition requires every included batch to be COMPOSED or later")
    try:
        baseline = composition_tokens(target.get("baseline_composition", ""))
        candidate = composition_tokens(composition)
        allowed = set()
        for bid in included:
            if bid in batches:
                allowed |= cumulative_delta_tokens(bid, batches, registry)
    except (ValueError, OSError, ET.ParseError) as e:
        return errors + [f"B1_FINAL composition validation failed: {e}"]

    if len(candidate) != len(set(candidate)):
        errors.append("B1_FINAL composition contains duplicate package entries")
    candidate_set = set(candidate)
    replacements = {}
    for bid in included:
        if bid in batches:
            merge_replacements(replacements, cumulative_baseline_replacements(bid, batches))
    replacement_errors, expected_baseline = validate_replaced_baseline(
        baseline, candidate, replacements, allowed, "B1_FINAL")
    errors.extend(replacement_errors)
    expected_baseline_set = set(expected_baseline)
    missing = sorted(allowed - candidate_set)
    if missing:
        errors.append(f"B1_FINAL missing selected batch/support packages: {missing}")
    unexpected = sorted(candidate_set - expected_baseline_set - allowed)
    if unexpected:
        errors.append(f"B1_FINAL contains undeclared packages: {unexpected}")

    if FINAL_RANK[stage] >= FINAL_RANK["RUNTIME_PASS"]:
        errors.extend(require_bound_evidence(
            "B1_FINAL", "runtime", artifacts.get("runtime_evidence") or [], composition))
    if FINAL_RANK[stage] >= FINAL_RANK["CLIENT_PASS"]:
        errors.extend(require_bound_evidence(
            "B1_FINAL", "client", artifacts.get("client_evidence") or [], composition))
    if stage == "READY":
        if not artifacts.get("g8_evidence"):
            errors.append("B1_FINAL READY requires explicit final-composition G8 evidence")
        else:
            errors.extend(require_bound_evidence(
                "B1_FINAL", "G8", artifacts.get("g8_evidence") or [], composition))
        not_ready = [bid for bid in included if bid in batches and batches[bid]["stage"] != "READY"]
        if not_ready:
            errors.append(f"B1_FINAL READY requires every included batch READY: {not_ready}")
    return errors


def validate_large_mod_exception(target, required=False):
    errors = []
    final = target.get("final_candidate") or {}
    exc = final.get("curation_exception") or {"status":"NONE"}
    status = exc.get("status")
    if status not in {"NONE","ACTIVE"}:
        return ["B1_FINAL curation_exception.status must be NONE or ACTIVE"]
    if status == "NONE":
        if required:
            errors.append("high-value large-mod curation exception is required")
        return errors
    if exc.get("kind") != "HIGH_VALUE_LARGE_MOD":
        errors.append("active curation exception kind must be HIGH_VALUE_LARGE_MOD")
    dims = exc.get("quality_dimensions") or []
    if len(set(dims)) < 5 or any(d not in LARGE_MOD_QUALITY for d in dims):
        errors.append("active curation exception requires at least five valid quality_dimensions")
    for field in ("candidate","coverage_gain","uniqueness","maintenance_delta","consolidation_plan","review_trigger"):
        if len(str(exc.get(field) or "").strip()) < 20:
            errors.append(f"active curation exception field {field} must contain a concrete justification")
    return errors

def curation_metrics(target):
    final = target.get("final_candidate") or {}
    comp = (final.get("artifacts") or {}).get("composition")
    metrics = {"batches":len(target.get("batches") or []),"workshop":0,"local":0,"non_vanilla":0}
    if final.get("stage") != "NOT_COMPOSED" and path_exists_in_head(comp):
        tokens = composition_tokens(comp)
        metrics["workshop"] = sum(t.startswith("W:") for t in tokens)
        metrics["local"] = sum(t.startswith("L:") for t in tokens)
        metrics["non_vanilla"] = metrics["workshop"] + metrics["local"]
    return metrics

def validate_execution_plan(target, plan):
    errors = []
    if plan.get("schema") != "qyz.product-execution-plan.v1":
        errors.append("PRODUCT_EXECUTION_PLAN schema mismatch")
    if plan.get("active_product") != target.get("target_release"):
        errors.append("execution plan active_product must match PRODUCT_TARGET.target_release")
    if plan.get("rollback_product") != target.get("baseline_release"):
        errors.append("execution plan rollback_product must match PRODUCT_TARGET.baseline_release")
    policy = plan.get("policy") or {}
    if policy.get("one_active_product_candidate") is not True:
        errors.append("execution plan must enforce one active product candidate")
    if policy.get("one_maintained_steam_collection") is not True:
        errors.append("execution plan must enforce one maintained Steam collection")
    if policy.get("max_active_workstreams") != 6:
        errors.append("execution plan max_active_workstreams must remain 6")
    if policy.get("max_consecutive_maintenance_prs") != 2:
        errors.append("execution plan maintenance budget must remain 2")
    if policy.get("workflow_growth") != "NO_NET_ADDITIONS":
        errors.append("execution plan must reuse existing workflows (NO_NET_ADDITIONS)")
    for key, expected in CURATION_POLICY.items():
        if policy.get(key) != expected:
            errors.append(f"execution plan curation policy {key} must remain {expected!r}")
    metrics = curation_metrics(target)
    over_soft_budget = (
        metrics["batches"] > CURATION_POLICY["soft_target_batch_budget"] or
        metrics["workshop"] > CURATION_POLICY["soft_final_workshop_budget"] or
        metrics["local"] > CURATION_POLICY["soft_final_local_support_budget"] or
        metrics["non_vanilla"] > CURATION_POLICY["soft_final_non_vanilla_budget"]
    )
    errors.extend(validate_large_mod_exception(target, required=over_soft_budget))

    delivery = plan.get("steam_delivery") or {}
    if delivery.get("maintained_collection_count") != 1:
        errors.append("exactly one maintained Steam collection is allowed")
    if str(delivery.get("collection_id")) != "3852311895":
        errors.append("the existing private Steam collection 3852311895 is the only delivery target")
    if delivery.get("visibility") != "Private":
        errors.append("the maintained Steam collection must remain Private")
    if delivery.get("separate_optional_collection") is not False:
        errors.append("separate optional Steam collections are not allowed")
    status = delivery.get("delivery_status")
    if status not in {"NOT_SYNCED", "SYNCED"}:
        errors.append("steam_delivery.delivery_status must be NOT_SYNCED or SYNCED")
    if status == "NOT_SYNCED" and delivery.get("owner_receipt"):
        errors.append("NOT_SYNCED delivery must not claim an owner receipt")
    if status == "SYNCED":
        final = target.get("final_candidate") or {}
        comp = (final.get("artifacts") or {}).get("composition")
        receipt = delivery.get("owner_receipt")
        if final.get("stage") != "READY":
            errors.append("Steam delivery cannot be SYNCED before B1_FINAL is READY")
        if not path_exists_in_head(receipt):
            errors.append("SYNCED delivery requires an owner readback receipt")
        elif path_exists_in_head(comp):
            receipt_text = Path(receipt).read_text(encoding="utf-8", errors="replace")
            profile_hash = canonical_digest(comp)
            if profile_hash not in receipt_text or "3852311895" not in receipt_text:
                errors.append("owner receipt must bind the exact B1 composition hash and collection ID")

    workstreams = plan.get("workstreams") or []
    max_streams = policy.get("max_active_workstreams", 0)
    if not workstreams or len(workstreams) > max_streams:
        errors.append(f"workstreams must contain 1..{max_streams} entries")
    by_id = {}
    assignments = {}
    for stream in workstreams:
        sid = stream.get("id")
        if not sid or sid in by_id:
            errors.append("workstream IDs must be non-empty and unique")
            continue
        by_id[sid] = stream
        for field in ("next_action", "consumer", "exit_condition"):
            value = str(stream.get(field) or "").strip()
            if len(value) < 20 or value.lower() in {"tbd", "todo", "none", "n/a"}:
                errors.append(f"{sid}: {field} must describe actionable work and its downstream consumer")
        for bid in stream.get("batch_ids") or []:
            if bid not in {b.get("id") for b in target.get("batches", [])}:
                errors.append(f"{sid}: unknown product batch {bid}")
            assignments.setdefault(bid, []).append(sid)
    for bid in [b.get("id") for b in target.get("batches", [])]:
        owners = assignments.get(bid, [])
        if len(owners) != 1:
            errors.append(f"{bid}: must have exactly one owning workstream; found {owners}")
    return errors


def validate_curation_transition(base_target, head_target, base_registry, head_registry, plan):
    errors = []
    policy = plan.get("policy") or {}
    base_tokens = declared_product_tokens(base_target, base_registry)
    head_tokens = declared_product_tokens(head_target, head_registry)
    base_workshop = sum(t.startswith("W:") for t in base_tokens)
    head_workshop = sum(t.startswith("W:") for t in head_tokens)
    if policy.get("net_workshop_growth_policy") == "HIGH_VALUE_EXCEPTION_REQUIRED" and head_workshop > base_workshop:
        errors.extend(validate_large_mod_exception(head_target, required=True))
        base_exc = (base_target.get("final_candidate") or {}).get("curation_exception")
        head_exc = (head_target.get("final_candidate") or {}).get("curation_exception")
        if base_exc == head_exc:
            errors.append("net Workshop growth requires a fresh or revised curation_exception for this candidate")
    return errors

def parse_pr_contract(body):
    values = {}
    for line in (body or "").splitlines():
        match = re.match(r"^\s*(Product-Impact|Workstream|Next-Consumer|Outcome|Merge-Intent)\s*:\s*(.*?)\s*$", line, re.I)
        if match:
            key = match.group(1).lower()
            if key in values:
                raise ValueError(f"PR contract repeats {match.group(1)}")
            values[key] = match.group(2)
    missing = [k for k in ("product-impact", "workstream", "next-consumer", "outcome", "merge-intent") if not values.get(k)]
    if missing:
        raise ValueError("PR body must declare Product-Impact, Workstream, Next-Consumer and Outcome")
    return values


def validate_pr_contract(body, advanced, b0_advanced, plan, is_draft=False):
    try:
        contract = parse_pr_contract(body)
    except ValueError as e:
        return [str(e)]
    expected = {item[0] for item in advanced}
    if b0_advanced:
        expected.add("B0_GATE")
    raw = contract["product-impact"]
    actual = set() if raw.upper() == "NONE" else {x.strip() for x in raw.split(",") if x.strip()}
    errors = []
    if actual != expected:
        errors.append(
            "PR Product-Impact must exactly match machine-detected progress; "
            f"expected={sorted(expected) or ['NONE']} actual={sorted(actual) or ['NONE']}"
        )
    streams = {s.get("id"): s for s in plan.get("workstreams", [])}
    sid = contract["workstream"]
    stream = streams.get(sid)
    if not stream:
        return errors + [f"PR Workstream is not in PRODUCT_EXECUTION_PLAN: {sid}"]
    consumer = contract["next-consumer"]
    outcome = contract["outcome"]
    merge_intent = contract["merge-intent"].upper()
    if merge_intent not in {"MERGE", "HOLD"}:
        errors.append("PR Merge-Intent must be MERGE or HOLD")
    elif merge_intent == "HOLD" and not is_draft:
        errors.append("PR Merge-Intent HOLD requires the GitHub PR to be a draft")
    elif merge_intent == "MERGE" and is_draft:
        errors.append("draft PRs must declare Merge-Intent HOLD")
    placeholders = {"none", "n/a", "na", "tbd", "todo", "later", "main", "product"}
    if len(consumer) < 16 or consumer.lower() in placeholders:
        errors.append("PR Next-Consumer must identify a concrete downstream consumer or explicitly advisory audit")
    if len(outcome) < 16 or outcome.lower() in placeholders:
        errors.append("PR Outcome must state a concrete deliverable")
    batch_impacts = expected - {"B1_FINAL", "B0_GATE"}
    owned = set(stream.get("batch_ids") or [])
    if batch_impacts and sid != "integration-acceptance" and not batch_impacts.issubset(owned):
        errors.append(f"PR Workstream {sid} does not own impacted batches {sorted(batch_impacts)}")
    if ({"B1_FINAL", "B0_GATE"} & expected) and sid != "integration-acceptance":
        errors.append("final-product or B0 release-gate progress must use integration-acceptance workstream")
    if sid == "governance-maintenance" and expected:
        errors.append("governance-maintenance cannot claim product progress")
    return errors


def validate_advanced_artifacts(base_target, head_target, advanced, changed_paths):
    errors = []
    changed = set(changed_paths)
    old_batches = batches_by_id(base_target)
    new_batches = batches_by_id(head_target)

    def require_changed(paths, label):
        paths = [p for p in paths if p]
        if not paths or not any(p in changed for p in paths):
            errors.append(f"{label}: stage advancement requires a new/updated evidence artifact in this PR")

    for bid, old_stage, new_stage in advanced:
        if bid == "B1_FINAL":
            old_final = base_target.get("final_candidate") or {"stage": "NOT_COMPOSED"}
            new_final = head_target.get("final_candidate") or {}
            old_rank = FINAL_RANK.get(old_final.get("stage"), 0)
            new_rank = FINAL_RANK.get(new_final.get("stage"), 0)
            art = new_final.get("artifacts") or {}
            if old_rank < FINAL_RANK["COMPOSED"] <= new_rank:
                require_changed([art.get("composition")], "B1_FINAL COMPOSED")
            if old_rank < FINAL_RANK["RUNTIME_PASS"] <= new_rank:
                require_changed(art.get("runtime_evidence") or [], "B1_FINAL RUNTIME_PASS")
            if old_rank < FINAL_RANK["CLIENT_PASS"] <= new_rank:
                require_changed(art.get("client_evidence") or [], "B1_FINAL CLIENT_PASS")
            if old_rank < FINAL_RANK["READY"] <= new_rank:
                require_changed(art.get("g8_evidence") or [], "B1_FINAL READY/G8")
            if old_rank > new_rank:
                reset = new_final.get("revalidation_reset") or {}
                require_changed([art.get("composition"), reset.get("evidence")], "B1_FINAL revalidation reset")
            continue

        old = old_batches.get(bid)
        new = new_batches.get(bid)
        if not new:
            errors.append(f"{bid}: advanced batch is missing from head target")
            continue
        old_rank = RANK[old["stage"]] if old else -1
        new_rank = RANK[new["stage"]]
        art = new.get("artifacts") or {}
        if old_rank < RANK["COMPOSED"] <= new_rank:
            require_changed([art.get("composition")], f"{bid} COMPOSED")
        if old_rank < RANK["RUNTIME_PASS"] <= new_rank:
            require_changed(art.get("runtime_evidence") or [], f"{bid} RUNTIME_PASS")
        if old_rank < RANK["CLIENT_PASS"] <= new_rank:
            require_changed(art.get("client_evidence") or [], f"{bid} CLIENT_PASS")
        if old_rank < RANK["READY"] <= new_rank:
            require_changed([REGISTRY], f"{bid} READY registry gates")
        if old and old_rank == new_rank:
            require_changed([art.get("composition")], f"{bid} same-stage product composition change")
        if old and old_rank > new_rank:
            reset = new.get("revalidation_reset") or {}
            require_changed([art.get("composition"), reset.get("evidence")], f"{bid} revalidation reset")
    return errors


def validate_target(target, registry):
    errors = []
    batches = batches_by_id(target)
    if not batches:
        errors.append("PRODUCT_TARGET must contain at least one batch")
    if not str(target.get("game_version") or "").strip():
        errors.append("PRODUCT_TARGET must bind an explicit game_version")
    if not isinstance(target.get("selection_policy_revision"), int) or target.get("selection_policy_revision") < 1:
        errors.append("PRODUCT_TARGET must bind selection_policy_revision >= 1")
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
    errors.extend(validate_final_candidate(target, registry, batches))
    return errors

def valid_revalidation_reset(spec, old_stage, new_stage):
    reset = spec.get("revalidation_reset")
    if not isinstance(reset, dict):
        return False
    if reset.get("from_stage") != old_stage or reset.get("to_stage") != new_stage:
        return False
    if new_stage != "COMPOSED":
        return False
    return (
        len(str(reset.get("reason") or "").strip()) >= 20 and
        len(str(reset.get("trigger") or "").strip()) >= 20
    )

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
        product_payload_changed = any(
            ob.get(key) != nb.get(key)
            for key in ("registry_ids", "support_additions", "inherits_batches", "revalidation_reset")
        ) or (ob.get("artifacts") or {}).get("composition") != (nb.get("artifacts") or {}).get("composition")
        if RANK[nb["stage"]] < RANK[ob["stage"]]:
            if not product_payload_changed or not valid_revalidation_reset(nb, ob["stage"], nb["stage"]):
                raise ValueError(
                    f"{bid}: stage regression {ob['stage']} -> {nb['stage']} requires a product-payload change "
                    "and explicit revalidation_reset to COMPOSED"
                )
        stage_advanced = RANK[nb["stage"]] > RANK[ob["stage"]]
        if stage_advanced or product_payload_changed:
            advanced.append((bid, ob["stage"], nb["stage"]))
    for bid in old:
        if bid not in new:
            raise ValueError(f"{bid}: deleting a target batch is not product progress; replace it explicitly")

    old_final = base_target.get("final_candidate")
    new_final = head_target.get("final_candidate")
    if old_final and not new_final:
        raise ValueError("B1_FINAL cannot be deleted once declared")
    if new_final:
        old_stage = (old_final or {}).get("stage", "NOT_COMPOSED")
        new_stage = new_final.get("stage", "NOT_COMPOSED")
        if old_stage not in FINAL_RANK or new_stage not in FINAL_RANK:
            raise ValueError("B1_FINAL has an invalid stage")
        final_reset_changed = (old_final or {}).get("revalidation_reset") != new_final.get("revalidation_reset")
        if FINAL_RANK[new_stage] < FINAL_RANK[old_stage]:
            if not final_reset_changed or not valid_revalidation_reset(new_final, old_stage, new_stage):
                raise ValueError(
                    f"B1_FINAL stage regression {old_stage} -> {new_stage} requires explicit "
                    "revalidation_reset to COMPOSED"
                )
        final_stage_advanced = FINAL_RANK[new_stage] > FINAL_RANK[old_stage]
        selection_policy_changed = base_target.get("selection_policy_revision") != head_target.get("selection_policy_revision")
        if final_stage_advanced or selection_policy_changed or final_reset_changed:
            advanced.append(("B1_FINAL", old_stage, new_stage))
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
    ap.add_argument("--base-ref")
    ap.add_argument("--head-ref", default="HEAD")
    ap.add_argument("--pr-body", default="")
    ap.add_argument("--pr-draft", choices=["true", "false"], default="false")
    ap.add_argument("--canonical-only", action="store_true")
    args = ap.parse_args()

    head_state_text = git_show(args.head_ref, STATE)
    head_target_text = git_show(args.head_ref, TARGET)
    head_registry_text = git_show(args.head_ref, REGISTRY)
    head_plan_text = git_show(args.head_ref, PLAN)
    if not all([head_state_text, head_target_text, head_registry_text, head_plan_text]):
        return fail("head is missing product-progress state/target/registry/execution-plan")

    try:
        head_state = load_json_text(head_state_text, "head state")
        head_target = load_json_text(head_target_text, "head target")
        registry = load_registry(head_registry_text)
        plan = load_json_text(head_plan_text, "head execution plan")
        errors = validate_target(head_target, registry)
        errors.extend(validate_execution_plan(head_target, plan))
    except ValueError as e:
        return fail(str(e))
    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    if args.canonical_only:
        print("PASS: canonical B1 target, replacement-first soft budgets with high-value exceptions, one final candidate, six owned workstreams and single private Steam delivery target")
        return 0
    if not args.base_ref:
        return fail("--base-ref is required unless --canonical-only is used")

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
        changed_paths = git_output("diff", "--name-only", f"{args.base_ref}...{args.head_ref}").splitlines()
        artifact_errors = validate_advanced_artifacts(base_target, head_target, advanced, changed_paths)
        is_draft = args.pr_draft == "true"
        contract_errors = validate_pr_contract(args.pr_body, advanced, b0_release_advanced, plan, is_draft)
        streak = maintenance_streak(args.base_ref, head_state.get("maintenance_epoch_main_sha"))
        merge_intent = parse_pr_contract(args.pr_body).get("merge-intent", "").upper()
        budget_streak = 0 if merge_intent == "HOLD" and is_draft else streak
        errors = validate_transition(base_state, head_state, advanced, budget_streak, b0_release_advanced)
        errors.extend(validate_curation_transition(base_target, head_target, base_registry, registry, plan))
        errors.extend(artifact_errors)
        errors.extend(contract_errors)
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
    print("PASS: PR contract and changed-artifact gates")
    return 0

if __name__ == "__main__":
    sys.exit(main())
