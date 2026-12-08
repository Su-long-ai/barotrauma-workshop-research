#!/usr/bin/env python3
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

DEFAULT_REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
DEFAULT_LOCK = Path("docs/preplay/collection/B0-public-payload-lock.json")
EXPECTED_COLLECTION = "3852311895"
EXPECTED_GAME_VERSION = "1.15.34.1"
PASS = {"PASS_EXACT", "PASS_PROFILE", "NOT_REQUIRED"}
DEP_OK = {"NO_GAPS_FOUND", "B0_PROFILE_CLOSED"}
GATE_COL = {
    "G0": "G0_Package", "G1": "G1_Load", "G2": "G2_Round",
    "G3": "G3_Content", "G4": "G4_Behavior", "G5": "G5_Campaign",
    "G6": "G6_StationTransition", "G7": "G7_Lifecycle",
    "G8": "G8_FinalComposition",
}


def read_registry(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def item(row):
    return {"id": row.get("WorkshopId") or row.get("RegistryId"), "title": row.get("Title", "")}


def build_report(rows, lock):
    blockers = []
    warnings = []

    def block(code, message, row=None, **extra):
        rec = {"code": code, "message": message, **extra}
        if row is not None:
            rec.update(item(row))
        blockers.append(rec)

    def warn(code, message, row=None, **extra):
        rec = {"code": code, "message": message, **extra}
        if row is not None:
            rec.update(item(row))
        warnings.append(rec)

    b0 = [r for r in rows if (r.get("ReleaseRole") or "").startswith("B0_")]
    active = [r for r in b0 if r.get("ReleaseRole") == "B0_ACTIVE"]
    sub_only = [r for r in b0 if r.get("ReleaseRole") == "B0_SUB_ONLY"]
    public_active = [r for r in active if r.get("Kind") == "WORKSHOP"]
    private_active = [r for r in active if r.get("Kind") == "PRIVATE_SUPPORT"]

    if len(active) != 21 or len(sub_only) != 2:
        block("B0_COUNT", "B0 must remain exactly 21 active + 2 subscription-only",
              observed={"active": len(active), "subscription_only": len(sub_only)})
    if len(b0) != 23:
        block("B0_TOTAL", "B0 must contain exactly 23 subscribed entries", observed=len(b0))

    for r in b0:
        if r.get("G0_Package") not in PASS:
            block("G0_IDENTITY", "Every B0 subscribed entry must have accepted G0 identity", r,
                  observed=r.get("G0_Package"))

    if lock.get("collection") != EXPECTED_COLLECTION:
        block("COLLECTION_ID", "Public payload lock points at the wrong Workshop collection",
              observed=lock.get("collection"), expected=EXPECTED_COLLECTION)
    if lock.get("release") != "B0":
        block("LOCK_RELEASE", "Public payload lock must describe B0", observed=lock.get("release"))
    if lock.get("game_version") != EXPECTED_GAME_VERSION:
        block("GAME_VERSION", "Public payload lock game version mismatch",
              observed=lock.get("game_version"), expected=EXPECTED_GAME_VERSION)
    profile_hash = str(lock.get("profile_sha256") or "")
    if not re.fullmatch(r"[0-9a-f]{64}", profile_hash):
        block("PROFILE_HASH", "Public payload lock must contain a full SHA-256 profile hash",
              observed=profile_hash)

    lock_active = {str(x.get("id")) for x in lock.get("active_public", []) if x.get("id")}
    lock_sub = {str(x) for x in lock.get("subscribe_only_public_ids", [])}
    registry_active = {r.get("WorkshopId") for r in public_active if r.get("WorkshopId")}
    registry_sub = {r.get("WorkshopId") for r in sub_only if r.get("WorkshopId")}

    if lock_active != registry_active:
        block("ACTIVE_PUBLIC_MEMBERSHIP",
              "B0 public payload lock and canonical registry disagree on enabled public Workshop items",
              missing_from_lock=sorted(registry_active - lock_active),
              extra_in_lock=sorted(lock_active - registry_active))
    if lock_sub != registry_sub:
        block("SUB_ONLY_MEMBERSHIP",
              "B0 public payload lock and canonical registry disagree on subscription-only items",
              missing_from_lock=sorted(registry_sub - lock_sub),
              extra_in_lock=sorted(lock_sub - registry_sub))

    if len(public_active) + len(private_active) != len(active):
        unexpected = [{**item(r), "kind": r.get("Kind")} for r in active
                      if r.get("Kind") not in {"WORKSHOP", "PRIVATE_SUPPORT"}]
        block("ACTIVE_KIND", "B0 active rows must be public Workshop or private support rows",
              unexpected=unexpected)

    for r in active:
        if r.get("DependencyState") not in DEP_OK:
            block("DEPENDENCY_CLOSURE", "B0 active dependency closure is not accepted", r,
                  observed=r.get("DependencyState"))
        if r.get("EvidenceImportState") != "CURRENT":
            block("EVIDENCE_IMPORT", "B0 active evidence import is not current", r,
                  observed=r.get("EvidenceImportState"))

        required = [x for x in (r.get("RequiredServerGates") or "").split("|") if x]
        for gate in required:
            col = GATE_COL.get(gate)
            if col is None:
                block("UNKNOWN_REQUIRED_GATE", "B0 row names an unknown required gate", r, gate=gate)
                continue
            value = r.get(col)
            if value not in PASS:
                block("REQUIRED_GATE", f"{gate} is required but not accepted", r,
                      gate=gate, observed=value, canonical_blocker=r.get("Blocker", ""))

        if r.get("G8_FinalComposition") not in PASS:
            block("G8_FINAL_COMPOSITION",
                  "Every enabled B0 entry must remain accepted in final composition",
                  r, observed=r.get("G8_FinalComposition"))

        if r.get("ClientRequired") == "YES" and r.get("ClientGate") not in PASS:
            block("CLIENT_GATE", "Mandatory graphical-client acceptance is not closed", r,
                  observed=r.get("ClientGate"), canonical_blocker=r.get("Blocker", ""))
        elif r.get("ClientRequired") == "CONDITIONAL" and r.get("ClientGate") not in PASS:
            warn("CONDITIONAL_CLIENT_GATE",
                 "Conditional client acceptance is still open; canonical promotion contract does not make it mandatory",
                 r, observed=r.get("ClientGate"))

    for r in public_active:
        if r.get("DriftState") != "MATCH_B0_PUBLIC_LOCK":
            block("PUBLIC_DRIFT_STATE", "Enabled public Workshop item is not bound to the B0 public lock", r,
                  observed=r.get("DriftState"))
    for r in private_active:
        if r.get("DriftState") != "MONITORED":
            block("PRIVATE_SUPPORT_DRIFT", "Private B0 support must remain explicitly monitored", r,
                  observed=r.get("DriftState"))
    for r in sub_only:
        if r.get("DriftState") != "DOWNLOAD_ONLY_PRESENT_B0_LOCK":
            block("SUB_ONLY_DRIFT", "Subscription-only B0 item is not bound to the download-only lock", r,
                  observed=r.get("DriftState"))

    gate_blockers = Counter(b.get("gate") for b in blockers if b.get("code") == "REQUIRED_GATE")
    return {
        "schema": "qyz.final-release-gate.v2",
        "target": {
            "collection": EXPECTED_COLLECTION,
            "release": "B0",
            "game_version": EXPECTED_GAME_VERSION,
            "profile_sha256": profile_hash,
        },
        "counts": {
            "registry_rows": len(rows),
            "b0_subscribed": len(b0),
            "b0_active": len(active),
            "b0_subscription_only": len(sub_only),
            "b0_public_active": len(public_active),
            "b0_private_active": len(private_active),
            "required_gate_blockers": dict(sorted(gate_blockers.items())),
            "blockers": len(blockers),
            "warnings": len(warnings),
        },
        "ready": not blockers,
        "blockers": blockers,
        "warnings": warnings,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    ap.add_argument("--lock", type=Path, default=DEFAULT_LOCK)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--allow-not-ready", action="store_true")
    args = ap.parse_args()

    rows = read_registry(args.registry)
    lock = json.loads(args.lock.read_text(encoding="utf-8-sig"))
    report = build_report(rows, lock)
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    print(encoded)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(encoded + "\n", encoding="utf-8")
    return 0 if report["ready"] or args.allow_not_ready else 2


if __name__ == "__main__":
    sys.exit(main())
