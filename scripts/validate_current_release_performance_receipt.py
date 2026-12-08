#!/usr/bin/env python3
import json
from pathlib import Path
import sys

ROOT = Path(".")
SERVER = ROOT / "docs/preplay/collection/B0-server-evidence.json"
ROUTES = ROOT / "docs/preplay/collection/B0-route-membership.json"
OWNER = ROOT / "docs/preplay/collection/B0-final-owner.json"
RECEIPT = ROOT / "projects/performance_stability_continuation_2026-12-08/CURRENT_MAIN_COMPOSITION_RECEIPT.json"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    for p in (SERVER, ROUTES, OWNER, RECEIPT):
        if not p.exists():
            print(f"ERROR: missing {p}")
            return 1

    server, routes, owner, receipt = map(load, (SERVER, ROUTES, OWNER, RECEIPT))
    errors = []

    if server.get("game_version") != receipt.get("game_version"):
        errors.append("game version drift")
    if server.get("profile_sha256") != receipt.get("b0_profile_sha256"):
        errors.append("B0 profile hash drift")
    if server.get("profile_semantic_sha256") != receipt.get("b0_profile_semantic_sha256"):
        errors.append("B0 semantic profile hash drift")
    if owner.get("fullTargetSHA") != receipt.get("owner_full_target_sha"):
        errors.append("owner full target hash drift")
    if owner.get("finalSteamOrderSHA") != receipt.get("owner_final_steam_order_sha"):
        errors.append("owner final Steam order hash drift")

    active = routes.get("route_public_active", {}).get("performance", [])
    if active != receipt.get("performance_public_active"):
        errors.append(f"performance active membership drift: {active!r}")

    not_release = set(routes.get("not_in_this_release", {}).get("performance", []))
    required_absent = set(receipt.get("performance_researched_not_in_release", []))
    # Rebound is explicitly declared by B0 route evidence. Shadow is a research-only
    # candidate and therefore may be absent from the route file entirely.
    if "3848036735" not in not_release:
        errors.append("B0 route map no longer explicitly excludes Rebound Guard")
    if "3848036735" not in required_absent:
        errors.append("receipt must keep Rebound in researched_not_in_release")
    if "3621263586" not in required_absent:
        errors.append("receipt must keep Shadow Culling out of current B0")

    active_all = set(server.get("public_workshop_active", []))
    if "3623124595" not in active_all:
        errors.append("Enhanced Loading missing from B0 public active list")
    if "3848036735" in active_all:
        errors.append("Rebound unexpectedly entered B0 public active list")
    if "3621263586" in active_all:
        errors.append("Shadow Culling unexpectedly entered B0 public active list")

    why = server.get("why_rebound_is_optional", {})
    if not why:
        errors.append("missing Rebound optional A/B evidence")
    else:
        for ship, rec in why.items():
            if not rec.get("both_profile_specific_windows_gates_pass"):
                errors.append(f"{ship}: Rebound optional A/B no longer passes")
            if rec.get("performance_comparison_claimed") is not False:
                errors.append(f"{ship}: optional A/B must not be mislabelled as performance efficacy")

    if receipt.get("gate_posture", {}).get("G6_station_transition") != "PENDING":
        errors.append("current performance G6 must remain PENDING until an A->B->C receipt exists")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    print("PASS: current B0 performance composition is pinned; old performance FULL G8 cannot silently transfer")
    return 0

if __name__ == "__main__":
    sys.exit(main())
