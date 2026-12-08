#!/usr/bin/env python3
import argparse
import csv
import json
import re
from hashlib import sha256
import sys
from collections import Counter
from pathlib import Path

DEFAULT_REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
DEFAULT_LOCK = Path("docs/preplay/collection/B0-public-payload-lock.json")
DEFAULT_OWNER_RECEIPT = Path("docs/preplay/collection/B0-final-owner.json")
DEFAULT_STATUS = Path("STATUS.json")
DEFAULT_SERVER_EVIDENCE = Path("docs/preplay/collection/B0-server-evidence.json")
DEFAULT_ROUTE_MEMBERSHIP = Path("docs/preplay/collection/B0-route-membership.json")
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


def build_report(rows, lock, owner_receipt, status, server_evidence, route_membership, server_evidence_sha256=None):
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

    # A public payload lock cannot prove the owner-only Workshop children. Bind the
    # canonical release gate to the already archived, privacy-preserving Steam owner
    # readback so 23/21/2 cannot be declared ready from repository shape alone.
    current_release = ((status.get("whole_collection") or {}).get("current_release") or {})
    selected_release = ((status.get("whole_collection") or {}).get("selected_first_release") or {})
    if owner_receipt.get("collectionId") != EXPECTED_COLLECTION:
        block("OWNER_COLLECTION_ID", "Owner readback points at the wrong collection",
              observed=owner_receipt.get("collectionId"), expected=EXPECTED_COLLECTION)
    if owner_receipt.get("snapshotPlan") != "B0":
        block("OWNER_RELEASE", "Owner readback must describe B0",
              observed=owner_receipt.get("snapshotPlan"))
    if owner_receipt.get("result") != "APPLIED_OWNER_PRIVATE_VERIFIED_TWICE":
        block("OWNER_VERIFICATION", "Owner collection mutation/readback is not the verified-twice receipt",
              observed=owner_receipt.get("result"))
    if owner_receipt.get("ownerVerified") is not True or owner_receipt.get("independentlyVerifiedAgain") is not True:
        block("OWNER_VERIFICATION", "Owner collection must be independently read back after the applied change")
    if owner_receipt.get("visibility") != "Private":
        block("OWNER_VISIBILITY", "B0 collection must remain Private in the owner readback",
              observed=owner_receipt.get("visibility"))
    if owner_receipt.get("privateIdentifiersIncluded") is not False:
        block("OWNER_PRIVACY", "Public owner receipt must not disclose private Workshop identifiers")

    owner_shape = {
        "members": owner_receipt.get("actual"),
        "wanted": owner_receipt.get("wanted"),
        "active": owner_receipt.get("active"),
        "subscription_only": owner_receipt.get("subscriptionOnly"),
    }
    if owner_shape != {"members": 23, "wanted": 23, "active": 21, "subscription_only": 2}:
        block("OWNER_B0_SHAPE", "Owner readback must remain exactly 23 members / 21 active / 2 subscription-only",
              observed=owner_shape)
    for field in ("missing", "extra", "duplicate", "requiredExternal",
                  "explicitReorderActions", "personalSubscriptionActions",
                  "itemContentEditorActions", "publicVisibilityActions"):
        if owner_receipt.get(field) != 0:
            block("OWNER_UNSAFE_DELTA", "Owner readback contains a missing/extra/unsafe Steam action",
                  field=field, observed=owner_receipt.get(field))
    if owner_receipt.get("relativeRetainedOrderPreserved") is not True:
        block("OWNER_ORDER", "Owner readback did not preserve retained collection order")

    if current_release.get("version") != "B0":
        block("STATUS_RELEASE", "STATUS current_release must remain B0",
              observed=current_release.get("version"))
    status_shape = {
        "members": current_release.get("members"),
        "active": current_release.get("active"),
        "subscription_only": current_release.get("subscription_only"),
        "visibility": current_release.get("visibility"),
    }
    if status_shape != {"members": 23, "active": 21, "subscription_only": 2, "visibility": "Private"}:
        block("STATUS_B0_SHAPE", "STATUS current_release no longer matches the delivered B0 owner shape",
              observed=status_shape)

    target_hash = owner_receipt.get("fullTargetSHA")
    if not re.fullmatch(r"[0-9a-f]{64}", str(target_hash or "")):
        block("OWNER_TARGET_HASH", "Owner readback must contain the full target member-set SHA-256",
              observed=target_hash)
    elif current_release.get("desired_member_set_sha256") != target_hash or current_release.get("owner_readback_member_set_sha256") != target_hash:
        block("OWNER_TARGET_HASH", "STATUS target/readback member-set hashes disagree with the owner receipt",
              owner=target_hash,
              desired=current_release.get("desired_member_set_sha256"),
              readback=current_release.get("owner_readback_member_set_sha256"))

    owner_order_hash = owner_receipt.get("finalSteamOrderSHA")
    if not re.fullmatch(r"[0-9a-f]{64}", str(owner_order_hash or "")):
        block("OWNER_ORDER_HASH", "Owner readback must contain the final Steam order SHA-256",
              observed=owner_order_hash)
    elif current_release.get("owner_collection_order_sha256") != owner_order_hash:
        block("OWNER_ORDER_HASH", "STATUS collection order hash disagrees with the owner readback",
              owner=owner_order_hash, status=current_release.get("owner_collection_order_sha256"))

    selected_profile = selected_release.get("source_profile_sha256")
    if selected_profile != profile_hash:
        block("OWNER_PROFILE_BRIDGE", "Delivered owner release is not bridged to the canonical B0 profile hash",
              owner_profile=selected_profile, public_lock_profile=profile_hash)

    lock_active = {str(x.get("id")) for x in lock.get("active_public", []) if x.get("id")}
    lock_sub = {str(x) for x in lock.get("subscribe_only_public_ids", [])}
    registry_active = {r.get("WorkshopId") for r in public_active if r.get("WorkshopId")}
    registry_sub = {r.get("WorkshopId") for r in sub_only if r.get("WorkshopId")}
    registry_supports = {r.get("Title") for r in private_active if r.get("Title")}

    # Bind the canonical B0 release shape to the preserved exact server profile and
    # primary-route ownership map. These are identity/load-order contracts, not new
    # runtime credit: unresolved G3/G6/G7/client gates remain fail-closed below.
    if server_evidence.get("game_version") != EXPECTED_GAME_VERSION:
        block("SERVER_GAME_VERSION", "B0 server evidence targets the wrong game version",
              observed=server_evidence.get("game_version"), expected=EXPECTED_GAME_VERSION)
    if server_evidence.get("profile_sha256") != profile_hash:
        block("SERVER_PROFILE_BRIDGE", "B0 server evidence and public payload lock disagree on the exact profile",
              server=server_evidence.get("profile_sha256"), public_lock=profile_hash)
    if server_evidence.get("gameplay_mod_packages") != 21:
        block("SERVER_ACTIVE_SHAPE", "B0 server evidence must bind exactly 21 active gameplay packages",
              observed=server_evidence.get("gameplay_mod_packages"))
    server_active = {str(x) for x in server_evidence.get("public_workshop_active", [])}
    server_sub = {str(x) for x in server_evidence.get("public_workshop_subscription_only", [])}
    server_support_order = server_evidence.get("required_local_support_names_in_profile_order", [])
    if server_active != registry_active:
        block("SERVER_PUBLIC_MEMBERSHIP", "Exact server profile public-active members disagree with the canonical registry",
              missing_from_server=sorted(registry_active - server_active),
              extra_in_server=sorted(server_active - registry_active))
    if server_sub != registry_sub:
        block("SERVER_SUB_ONLY_MEMBERSHIP", "Exact server profile subscription-only members disagree with the canonical registry",
              missing_from_server=sorted(registry_sub - server_sub),
              extra_in_server=sorted(server_sub - registry_sub))
    if set(server_support_order) != registry_supports or len(server_support_order) != len(registry_supports):
        block("SERVER_SUPPORT_MEMBERSHIP", "Exact server profile private-support set disagrees with the canonical registry",
              server_supports=server_support_order, registry_supports=sorted(registry_supports))
    if server_evidence_sha256 is not None and selected_release.get("server_evidence_sha256") != server_evidence_sha256:
        block("SERVER_EVIDENCE_HASH", "STATUS does not bind the exact B0 server evidence bytes",
              observed=selected_release.get("server_evidence_sha256"), actual=server_evidence_sha256)

    if route_membership.get("release") != "B0":
        block("ROUTE_RELEASE", "B0 route-membership map must describe B0",
              observed=route_membership.get("release"))
    if route_membership.get("source_profile_sha256") != profile_hash:
        block("ROUTE_PROFILE_BRIDGE", "Route membership and public payload lock disagree on the exact profile",
              route=route_membership.get("source_profile_sha256"), public_lock=profile_hash)
    routed = []
    for values in (route_membership.get("route_public_active") or {}).values():
        routed.extend(str(x) for x in values)
    if len(routed) != len(set(routed)):
        block("ROUTE_DUPLICATE_PRIMARY", "A public-active B0 package appears in more than one primary route")
    if set(routed) != registry_active:
        block("ROUTE_PUBLIC_MEMBERSHIP", "Primary-route ownership does not cover exactly the B0 public-active set",
              missing_from_routes=sorted(registry_active - set(routed)),
              extra_in_routes=sorted(set(routed) - registry_active))
    route_sub = {str(x) for x in route_membership.get("subscribe_only_public_ids", [])}
    if route_sub != registry_sub:
        block("ROUTE_SUB_ONLY_MEMBERSHIP", "Route map subscription-only set disagrees with the canonical registry",
              missing_from_routes=sorted(registry_sub - route_sub),
              extra_in_routes=sorted(route_sub - registry_sub))
    route_supports = route_membership.get("support_names", [])
    if route_supports != server_support_order or set(route_supports) != registry_supports:
        block("ROUTE_SUPPORT_ORDER", "Route map and exact server profile disagree on the six private supports/order",
              route_supports=route_supports, server_supports=server_support_order)
    if selected_release.get("owner_native_preset_sha256") != owner_receipt.get("releasedNativePresetSHA256"):
        block("OWNER_NATIVE_PRESET_HASH", "STATUS and owner readback disagree on the released native preset",
              status=selected_release.get("owner_native_preset_sha256"),
              owner=owner_receipt.get("releasedNativePresetSHA256"))
    if current_release.get("active_order_sha256") != current_release.get("validated_active_order_sha256"):
        block("ACTIVE_ORDER_HASH", "STATUS active-order hash is not equal to its validated order hash",
              active=current_release.get("active_order_sha256"),
              validated=current_release.get("validated_active_order_sha256"))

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
    ap.add_argument("--owner-receipt", type=Path, default=DEFAULT_OWNER_RECEIPT)
    ap.add_argument("--status", type=Path, default=DEFAULT_STATUS)
    ap.add_argument("--server-evidence", type=Path, default=DEFAULT_SERVER_EVIDENCE)
    ap.add_argument("--route-membership", type=Path, default=DEFAULT_ROUTE_MEMBERSHIP)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--allow-not-ready", action="store_true")
    args = ap.parse_args()

    rows = read_registry(args.registry)
    lock = json.loads(args.lock.read_text(encoding="utf-8-sig"))
    owner_receipt = json.loads(args.owner_receipt.read_text(encoding="utf-8-sig"))
    status = json.loads(args.status.read_text(encoding="utf-8-sig"))
    server_raw = args.server_evidence.read_bytes()
    server_evidence = json.loads(server_raw.decode("utf-8-sig"))
    route_membership = json.loads(args.route_membership.read_text(encoding="utf-8-sig"))
    report = build_report(
        rows, lock, owner_receipt, status, server_evidence, route_membership,
        sha256(server_raw).hexdigest(),
    )
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    print(encoded)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(encoded + "\n", encoding="utf-8")
    return 0 if report["ready"] or args.allow_not_ready else 2


if __name__ == "__main__":
    sys.exit(main())
