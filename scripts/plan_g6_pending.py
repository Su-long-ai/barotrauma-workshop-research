#!/usr/bin/env python3
"""Build a deterministic queue for unresolved G6 station-transition acceptance.

This planner never promotes registry rows. It only selects rows where G6 is
required and still PENDING, then orders the queue so already-mature release
profiles are exercised before lower-value research candidates.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

PASS = {"PASS_EXACT", "PASS_PROFILE"}
SATISFIED = PASS | {"NOT_REQUIRED"}
GATE_COLUMNS = {
    "G0": "G0_Package", "G1": "G1_Load", "G2": "G2_Round",
    "G3": "G3_Content", "G4": "G4_Behavior", "G5": "G5_Campaign",
    "G6": "G6_StationTransition", "G7": "G7_Lifecycle",
    "G8": "G8_FinalComposition",
}
ROLE_RANK = {
    "B0_ACTIVE": 0,
    "MAIN": 1,
    "CORE": 1,
    "OPTIONAL": 2,
    "EXPERIMENTAL": 3,
    "HOLD": 4,
}


def required_gates(row: dict[str, str]) -> set[str]:
    raw = (row.get("RequiredServerGates") or "").replace("|", ";").replace(" ", ";")
    return {part for part in raw.split(";") if part}


def maturity(row: dict[str, str]) -> int:
    return sum(
        row.get(name) in PASS
        for name in ("G0_Package", "G1_Load", "G2_Round", "G3_Content",
                     "G4_Behavior", "G5_Campaign", "G7_Lifecycle",
                     "G8_FinalComposition")
    )


def profile_hint(row: dict[str, str]) -> str:
    role = row.get("ReleaseRole") or ""
    route = row.get("PrimaryRoute") or "unassigned"
    if role == "B0_ACTIVE":
        return "exact-b0"
    if route == "fleet":
        return f"vessel:{row.get('RegistryId', '')}"
    return f"route:{route}"


def other_required_gaps(row: dict[str, str]) -> list[str]:
    gaps = []
    for gate in sorted(required_gates(row)):
        if gate == "G6":
            continue
        col = GATE_COLUMNS.get(gate)
        if col and row.get(col) not in SATISFIED:
            gaps.append(f"{gate}:{row.get(col, '')}")
    return gaps


def sort_key(row: dict[str, str]):
    role = row.get("ReleaseRole") or ""
    gaps = other_required_gaps(row)
    return (
        len(gaps),
        ROLE_RANK.get(role, 5),
        0 if row.get("G5_Campaign") in PASS else 1,
        0 if row.get("G7_Lifecycle") in PASS else 1,
        -maturity(row),
        row.get("PrimaryRoute") or "",
        row.get("Title") or "",
        row.get("RegistryId") or "",
    )


def build_plan(registry: Path) -> dict:
    with registry.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    pending = [
        row for row in rows
        if "G6" in required_gates(row)
        and row.get("G6_StationTransition") == "PENDING"
    ]
    pending.sort(key=sort_key)

    queue = []
    for ordinal, row in enumerate(pending, start=1):
        queue.append({
            "ordinal": ordinal,
            "registry_id": row.get("RegistryId", ""),
            "workshop_id": row.get("WorkshopId", ""),
            "title": row.get("Title", ""),
            "primary_route": row.get("PrimaryRoute", ""),
            "release_role": row.get("ReleaseRole", ""),
            "promotion_state": row.get("PromotionState", ""),
            "profile_hint": profile_hint(row),
            "maturity_pass_count": maturity(row),
            "other_required_gap_count": len(other_required_gaps(row)),
            "other_required_gaps": other_required_gaps(row),
            "g6_closes_all_required_server_gaps": not other_required_gaps(row),
            "g5": row.get("G5_Campaign", ""),
            "g7": row.get("G7_Lifecycle", ""),
            "g8": row.get("G8_FinalComposition", ""),
            "client_gate": row.get("ClientGate", ""),
            "blocker": row.get("Blocker", ""),
        })

    return {
        "schema": "qyz.g6.registry-queue.v1",
        "registry": str(registry),
        "registry_rows": len(rows),
        "g6_pending_required": len(queue),
        "counts_by_route": dict(sorted(Counter(x["primary_route"] for x in queue).items())),
        "counts_by_profile_hint": dict(sorted(Counter(x["profile_hint"] for x in queue).items())),
        "counts_by_other_required_gap_count": dict(sorted(
            Counter(x["other_required_gap_count"] for x in queue).items()
        )),
        "g6_only_required_gap": sum(
            1 for x in queue if x["g6_closes_all_required_server_gaps"]
        ),
        "queue": queue,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--registry",
        default="docs/governance/GLOBAL_MOD_REGISTRY.csv",
        type=Path,
    )
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    plan = build_plan(args.registry)
    rendered = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
