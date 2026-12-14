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
    c = p2.get("destination_bc_index")
    require(errors, isinstance(a, int) and isinstance(b, int), "phase1 save indices missing")
    require(errors, isinstance(b2, int), "phase2 reloaded B save index missing")
    require(errors, isinstance(c, int), "phase2 onward C index missing")
    require(errors, a != b, "A and B persisted locations are identical")
    require(errors, b == b2, "reloaded B does not match phase1 B")
    require(errors, c not in {a, b}, "onward C must be distinct from A and B")
    require(errors, p1.get("destination_ab_index") == b, "persisted B is not selected A->B destination")
    require(errors, p1.get("selected_destination_reached") is True, "phase1 selected B destination not proven")
    require(errors, p2.get("reload_location_matches") is True, "B reload proof missing")

    b_loc = p1.get("destination_ab_location") or {}
    b_type = str(b_loc.get("type", "")).strip().lower()
    require(errors, bool(b_loc), "phase1 selected B metadata missing")
    require(
        errors,
        bool(b_type) and b_type not in {"none", "endlocation"},
        f"phase1 selected B is not a station location: {b_loc!r}",
    )

    c_loc = p2.get("destination_bc_location")
    require(errors, isinstance(c_loc, dict) and bool(c_loc), "phase2 selected C metadata missing")
    # C may be an ordinary map node. The canonical gate requires the reloaded B
    # outpost to depart into a real next travel round; it does not require C to
    # contain an outpost or to be settled in this receipt.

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
        require(errors, not phase.get("hard_errors"), f"{label} contains hard server errors")

        permission = phase.get(
            "selection_ab_permission" if label == "phase1" else "selection_bc_permission"
        ) or {}
        require(errors, bool(permission), f"{label} ManageMap permission receipt missing")
        require(errors, permission.get("explicit_rejection") is not True, f"{label} ManageMap permission rejected")

    # A->B is the station-arrival half of G6, so it must really reach B's outpost.
    require(
        errors,
        p1.get("controlled_acceleration") == "teleportsub endoutpost",
        "phase1 did not reach a real B destination outpost",
    )
    require(errors, p1.get("b_outpost_round_started") is True, "B destination outpost round did not start")

    # After a clean process reload at B, G6 only requires a second production
    # departure and the next real B->C travel round.
    require(errors, p2.get("bc_round_started") is True, "B->C travel round did not start")

    require(errors, (p1.get("client_initial_ingame") or {}).get("ingame") == 1, "phase1 client not in game")
    ab_client = p1.get("client_ab_ingame") or {}
    require(errors, ab_client.get("connected") == 1, "A->B client connection missing")
    require(errors, int(ab_client.get("disconnects", 0) or 0) == 0, "A->B client disconnected")
    require(errors, (p2.get("client_reload_ingame") or {}).get("ingame") == 1, "reloaded B client not in game")
    bc_client = p2.get("client_bc_ingame") or {}
    require(errors, bc_client.get("connected") == 1, "B->C client connection missing")
    require(errors, int(bc_client.get("disconnects", 0) or 0) == 0, "B->C client disconnected")
    require(errors, p1.get("client_initial_has_character") is True, "phase1 initial live character witness missing")
    require(errors, p1.get("client_has_character") is True, "A->B live character witness missing")
    require(errors, p2.get("client_reload_has_character") is True, "reloaded B live character witness missing")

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
