#!/usr/bin/env python3
"""Pack a strict G6 transition result with immutable profile/runtime identity."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_validator():
    here = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("validate_g6_result", here / "validate_g6_result.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", required=True, type=Path)
    ap.add_argument("--identity", required=True, type=Path)
    ap.add_argument("--game-version", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--variant", default="")
    ap.add_argument("--submarine", default="")
    ap.add_argument("--vessel-workshop-id", default="")
    ap.add_argument("--source-commit", default="")
    ap.add_argument("--runtime-log-identity", type=Path)
    ap.add_argument("--vessel-source-proof", type=Path)
    ap.add_argument("--state-proof", type=Path)
    ap.add_argument(
        "--evidence-status",
        choices=("PASS_PROFILE", "PASS_EXACT"),
        default="PASS_PROFILE",
    )
    args = ap.parse_args()

    result = json.loads(args.result.read_text(encoding="utf-8"))
    identity = json.loads(args.identity.read_text(encoding="utf-8"))
    validator = load_validator()
    transition_errors = validator.validate(result)

    identity_errors = []
    profile_sha = str(identity.get("profile_sha256") or "")
    server_sha = str(identity.get("server_exe_sha256") or "")
    packages = identity.get("packages")
    if not isinstance(packages, list):
        # Product exact-profile receipts use "production_packages"; accept the
        # same immutable tree-hash shape instead of forcing a second identity file.
        packages = identity.get("production_packages")
    if len(profile_sha) != 64:
        identity_errors.append("identity profile_sha256 missing/invalid")
    if len(server_sha) != 64:
        identity_errors.append("identity server_exe_sha256 missing/invalid")
    if not isinstance(packages, list):
        identity_errors.append("identity packages must be a list")
        packages = []
    for i, pkg in enumerate(packages):
        if len(str(pkg.get("tree_sha256") or "")) != 64:
            identity_errors.append(f"package {i} tree_sha256 missing/invalid")

    runtime_log_identity = None
    runtime_log_identity_sha256 = ""
    if args.runtime_log_identity:
        runtime_log_identity = json.loads(args.runtime_log_identity.read_text(encoding="utf-8"))
        runtime_log_identity_sha256 = sha256_file(args.runtime_log_identity)
        if runtime_log_identity.get("schema") not in {
            "qyz.g6.runtime-log-identity.v1",
            "qyz.g6.runtime-log-identity.v2",
        }:
            identity_errors.append("runtime log identity schema mismatch")
        if runtime_log_identity.get("pass") is not True:
            identity_errors.append("runtime log identity is not passing")
        if runtime_log_identity.get("expected_version") != args.game_version:
            identity_errors.append("runtime log identity game version mismatch")
        if runtime_log_identity.get("expected_submarine") != args.submarine:
            identity_errors.append("runtime log identity submarine mismatch")

    vessel_source_proof = None
    vessel_source_proof_sha256 = ""
    if args.vessel_source_proof:
        vessel_source_proof = json.loads(args.vessel_source_proof.read_text(encoding="utf-8"))
        vessel_source_proof_sha256 = sha256_file(args.vessel_source_proof)
        if vessel_source_proof.get("schema") != "qyz.g6.generated-vessel-source-proof.v1":
            identity_errors.append("vessel source proof schema mismatch")
        if vessel_source_proof.get("pass") is not True:
            identity_errors.append("vessel source proof is not passing")
        if str(vessel_source_proof.get("source_workshop_id") or "") != str(args.vessel_workshop_id or ""):
            identity_errors.append("vessel source proof Workshop ID mismatch")
        if str(vessel_source_proof.get("profile_sha256") or "") != profile_sha:
            identity_errors.append("vessel source proof profile SHA mismatch")
        if str(vessel_source_proof.get("game_version") or "") != args.game_version:
            identity_errors.append("vessel source proof game version mismatch")
        if str(vessel_source_proof.get("submarine") or "") != args.submarine:
            identity_errors.append("vessel source proof submarine mismatch")
        generated_name = str(vessel_source_proof.get("generated_package_name") or "")
        generated_tree = str(vessel_source_proof.get("generated_package_tree_sha256") or "")
        matched = [
            p for p in packages
            if p.get("type") == "Local"
            and str(p.get("name") or "") == generated_name
            and str(p.get("tree_sha256") or "") == generated_tree
        ]
        if not generated_name or len(generated_tree) != 64 or not matched:
            identity_errors.append(
                "vessel source proof generated package name/tree is absent from exact profile identity"
            )

    state = None
    if args.state_proof:
        state = json.loads(args.state_proof.read_text(encoding="utf-8"))
    if args.evidence_status == "PASS_EXACT" and not state:
        identity_errors.append(
            "PASS_EXACT requires candidate-specific --state-proof; "
            "profile transition alone can only recommend PASS_PROFILE"
        )

    p1 = result.get("phase1") or {}
    p2 = result.get("phase2") or {}
    receipt = {
        "schema": "qyz.g6.acceptance-receipt.v1",
        "gate": "G6",
        "game_version": args.game_version,
        "variant": args.variant,
        "submarine": args.submarine,
        "vessel_workshop_id": args.vessel_workshop_id,
        "source_commit": args.source_commit,
        "result_path": str(args.result),
        "result_sha256": sha256_file(args.result),
        "identity_path": str(args.identity),
        "identity_sha256": sha256_file(args.identity),
        "profile_sha256": profile_sha,
        "server_exe_sha256": server_sha,
        "packages": packages,
        "runtime_log_identity_path": str(args.runtime_log_identity) if args.runtime_log_identity else "",
        "runtime_log_identity_sha256": runtime_log_identity_sha256,
        "runtime_log_identity": runtime_log_identity,
        "vessel_source_proof_path": str(args.vessel_source_proof) if args.vessel_source_proof else "",
        "vessel_source_proof_sha256": vessel_source_proof_sha256,
        "vessel_source_proof": vessel_source_proof,
        "locations": {
            "A": (p1.get("a_save") or {}).get("current"),
            "A_index": (p1.get("a_save") or {}).get("current_index"),
            "B": (p1.get("b_save") or {}).get("current"),
            "B_index": (p1.get("b_save") or {}).get("current_index"),
            "reload_B_index": (p2.get("b_save") or {}).get("current_index"),
            "C_target": p2.get("destination_bc_location"),
            "C_target_index": p2.get("destination_bc_index"),
            "B_to_C_round_started": p2.get("bc_round_started"),
        },
        "selected_destinations": {
            "A_to_B": p1.get("destination_ab_location"),
            "A_to_B_index": p1.get("destination_ab_index"),
            "B_to_C": p2.get("destination_bc_location"),
            "B_to_C_index": p2.get("destination_bc_index"),
        },
        "save_receipt": result.get("save_receipt") or [],
        "state_proof": state,
        "requested_evidence_status": args.evidence_status,
        "recommended_registry_status": (
            args.evidence_status if not transition_errors and not identity_errors else "BLOCKED"
        ),
        "transition_validation_errors": transition_errors,
        "identity_validation_errors": identity_errors,
        "pass": not transition_errors and not identity_errors,
        "promotion_boundary": (
            "This receipt never edits GLOBAL_MOD_REGISTRY. PASS_PROFILE proves exact-profile "
            "G6 compatibility only. PASS_EXACT additionally requires candidate-specific state proof."
        ),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
