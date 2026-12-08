#!/usr/bin/env python3
"""Fail-closed validator for qyz.g6.station-transition.v1 receipts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def require(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def current_index(obj):
    return (obj or {}).get("current_index")


def validate(payload: dict) -> list[str]:
    errors: list[str] = []
    require(errors, payload.get("schema") == "qyz.g6.station-transition.v1", "schema mismatch")
    require(errors, payload.get("pass") is True, "top-level pass is not true")

    p1 = payload.get("phase1") or {}
    p2 = payload.get("phase2") or {}
    require(errors, p1.get("phase_pass") is True, "phase1 did not pass")
    require(errors, p2.get("phase_pass") is True, "phase2 did not pass")
    require(errors, "probe_error" not in p1, "phase1 contains probe_error")
    require(errors, "probe_error" not in p2, "phase2 contains probe_error")

    a = current_index(p1.get("a_save"))
    b = current_index(p1.get("b_save"))
    b2 = current_index(p2.get("b_save"))
    c = current_index(p2.get("c_save"))
    require(errors, isinstance(a, int) and isinstance(b, int), "phase1 save indices missing")
    require(errors, isinstance(b2, int) and isinstance(c, int), "phase2 save indices missing")
    require(errors, a != b, "A and B persisted locations are identical")
    require(errors, b == b2, "reloaded B does not match phase1 B")
    require(errors, b2 != c, "B and C persisted locations are identical")
    require(errors, p1.get("destination_ab_index") == b, "persisted B is not selected A->B destination")
    require(errors, p2.get("destination_bc_index") == c, "persisted C is not selected B->C destination")
    require(errors, p1.get("selected_destination_reached") is True, "phase1 selected destination not proven")
    require(errors, p2.get("selected_destination_reached") is True, "phase2 selected destination not proven")
    require(errors, p2.get("reload_location_matches") is True, "B reload proof missing")

    for label, phase, location_key in (
        ("phase1", p1, "destination_ab_location"),
        ("phase2", p2, "destination_bc_location"),
    ):
        loc = phase.get(location_key) or {}
        loc_type = str(loc.get("type", "")).strip().lower()
        require(errors, bool(loc), f"{label} selected destination metadata missing")
        require(
            errors,
            bool(loc_type) and loc_type not in {"none", "endlocation"},
            f"{label} selected destination is not a station location: {loc!r}",
        )

    for label, phase, selection_key, leave_key in (
        ("phase1", p1, "selection_ab_production_request", "leave_a_production_request"),
        ("phase2", p2, "selection_bc_production_request", "leave_b_production_request"),
    ):
        selection = phase.get(selection_key) or {}
        leave = phase.get(leave_key) or {}
        require(errors, selection.get("flag_consumed") is True, f"{label} selection control flag not consumed")
        require(errors, selection.get("send_marker_seen") is True, f"{label} production selection send marker missing")
        require(errors, leave.get("flag_consumed") is True, f"{label} transition control flag not consumed")
        require(errors, leave.get("send_marker_seen") is True, f"{label} production transition send marker missing")
        require(errors, phase.get("transition_signal_seen") is True, f"{label} server transition signal missing")
        require(
            errors,
            phase.get("controlled_acceleration") == "teleportsub endoutpost",
            f"{label} did not reach a real destination outpost",
        )
        outpost_key = "b_outpost_round_started" if label == "phase1" else "c_outpost_round_started"
        require(errors, phase.get(outpost_key) is True, f"{label} destination outpost round did not start")
        require(errors, not phase.get("hard_errors"), f"{label} contains hard server errors")

        permission = phase.get(
            "selection_ab_permission" if label == "phase1" else "selection_bc_permission"
        ) or {}
        require(errors, bool(permission), f"{label} ManageMap permission receipt missing")
        require(errors, permission.get("explicit_rejection") is not True, f"{label} ManageMap permission rejected")

    require(errors, (p1.get("client_initial_ingame") or {}).get("ingame") == 1, "phase1 client not in game")
    require(errors, (p1.get("client_ab_ingame") or {}).get("ingame") == 1, "A->B client not in game")
    require(errors, (p2.get("client_reload_ingame") or {}).get("ingame") == 1, "reloaded B client not in game")
    require(errors, (p2.get("client_bc_ingame") or {}).get("ingame") == 1, "B->C client not in game")
    require(errors, p1.get("client_initial_has_character") is True, "phase1 initial live character witness missing")
    require(errors, p1.get("client_has_character") is True, "A->B live character witness missing")
    require(errors, p2.get("client_reload_has_character") is True, "reloaded B live character witness missing")
    require(errors, p2.get("client_has_character") is True, "B->C live character witness missing")

    receipts = payload.get("save_receipt") or []
    require(errors, len(receipts) > 0, "save receipt missing")
    for i, receipt in enumerate(receipts):
        require(errors, bool(receipt.get("sha256")), f"save receipt {i} sha256 missing")
        require(errors, int(receipt.get("size", 0) or 0) > 0, f"save receipt {i} size invalid")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("result", type=Path)
    args = ap.parse_args()
    payload = json.loads(args.result.read_text(encoding="utf-8"))
    errors = validate(payload)
    print(json.dumps({
        "schema": "qyz.g6.receipt-validation.v1",
        "result": str(args.result),
        "pass": not errors,
        "errors": errors,
    }, ensure_ascii=False, indent=2))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
