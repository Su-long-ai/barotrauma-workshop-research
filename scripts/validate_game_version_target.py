#!/usr/bin/env python3
from __future__ import annotations
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs/governance/GAME_VERSION_TARGET.json"
PLAN = ROOT / "release/b1-final/PUBLIC_RELEASE_PLAN.json"
PRODUCT = ROOT / "docs/governance/PRODUCT_TARGET.json"
BINDING = ROOT / "projects/product_candidate/B1_FINAL_V1_BINDING.json"

STAGE_RANK = {"SELECTED": 0, "COMPOSED": 1, "RUNTIME_PASS": 2, "CLIENT_PASS": 3, "READY": 4}

def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def main() -> int:
    errors = []
    target = load(TARGET)
    plan = load(PLAN)
    product = load(PRODUCT)
    binding = load(BINDING)

    resolved = str((target.get("resolved") or {}).get("version") or "")
    previous = str(target.get("previous_product_version") or "")
    policy = target.get("policy")

    if policy != "FOLLOW_STEAM_PUBLIC_LATEST":
        errors.append("POLICY_NOT_LATEST")
    if not resolved:
        errors.append("RESOLVED_VERSION_MISSING")

    stale = bool(previous and resolved and previous != resolved)
    gates = plan.get("release_gates") or {}
    runtime_status = (gates.get("exact_final_runtime") or {}).get("status")
    sp1_status = (gates.get("exact_final_server_performance") or {}).get("status")
    final_stage = ((product.get("final_candidate") or {}).get("stage"))
    binding_stage = binding.get("stage")

    if stale:
        if runtime_status == "PASS_EXACT":
            errors.append("STALE_RUNTIME_STILL_CREDITED")
        if sp1_status == "PASS_EXACT":
            errors.append("STALE_SP1_STILL_CREDITED")
        if STAGE_RANK.get(final_stage, 99) > STAGE_RANK["COMPOSED"]:
            errors.append("FINAL_STAGE_TOO_HIGH_FOR_STALE_VERSION")
        if STAGE_RANK.get(binding_stage, 99) > STAGE_RANK["COMPOSED"]:
            errors.append("BINDING_STAGE_TOO_HIGH_FOR_STALE_VERSION")

    out = {
        "schema": "qyz.game-version-target-validation.v1",
        "policy": policy,
        "resolved_version": resolved,
        "previous_product_version": previous,
        "version_changed": stale,
        "runtime_status": runtime_status,
        "sp1_status": sp1_status,
        "final_stage": final_stage,
        "binding_stage": binding_stage,
        "errors": errors,
        "pass": not errors,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if not errors else 2

if __name__ == "__main__":
    raise SystemExit(main())
