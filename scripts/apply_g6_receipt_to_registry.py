#!/usr/bin/env python3
"""Apply an already-validated G6 receipt to explicitly named registry rows.

Default mode is dry-run. This tool never broad-promotes every package in a profile
and never changes PromotionState; the global registry validator remains authoritative.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", type=Path, default=Path("docs/governance/GLOBAL_MOD_REGISTRY.csv"))
    ap.add_argument("--receipt", required=True, type=Path)
    ap.add_argument("--registry-id", action="append", required=True, dest="registry_ids")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
    if receipt.get("schema") != "qyz.g6.acceptance-receipt.v1":
        raise SystemExit("receipt schema mismatch")
    if receipt.get("pass") is not True:
        raise SystemExit("receipt is not passing")
    status = receipt.get("recommended_registry_status")
    if status not in {"PASS_PROFILE", "PASS_EXACT"}:
        raise SystemExit(f"unsupported receipt status: {status!r}")

    profile_sha = str(receipt.get("profile_sha256") or "")
    if not re.fullmatch(r"[0-9a-f]{64}", profile_sha):
        raise SystemExit("receipt profile_sha256 missing/invalid")
    runtime_identity = receipt.get("runtime_log_identity")
    if not isinstance(runtime_identity, dict) or runtime_identity.get("pass") is not True:
        raise SystemExit("receipt lacks passing observed runtime-log identity")
    if runtime_identity.get("expected_version") != receipt.get("game_version"):
        raise SystemExit("runtime-log identity version disagrees with receipt game_version")
    if runtime_identity.get("expected_submarine") != receipt.get("submarine"):
        raise SystemExit("runtime-log identity submarine disagrees with receipt submarine")

    package_ids = {
        str(pkg.get("id"))
        for pkg in receipt.get("packages") or []
        if pkg.get("id") not in (None, "")
    }
    vessel_id = str(receipt.get("vessel_workshop_id") or "")
    if status == "PASS_EXACT" and not receipt.get("state_proof"):
        raise SystemExit("PASS_EXACT receipt lacks candidate-specific state_proof")

    raw = args.registry.read_text(encoding="utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw))
    fieldnames = list(reader.fieldnames or [])
    rows = list(reader)
    by_id = {row.get("RegistryId", ""): row for row in rows}

    targets = []
    errors = []
    seen = set()
    receipt_sha = sha256_file(args.receipt)
    evidence_token = (
        f"G6:{args.receipt.as_posix()}#sha256={receipt_sha};"
        f"profile={receipt.get('profile_sha256','')};status={status}"
    )

    for rid in args.registry_ids:
        if rid in seen:
            continue
        seen.add(rid)
        row = by_id.get(rid)
        if row is None:
            errors.append(f"{rid}: registry row not found")
            continue
        required = {x for x in (row.get("RequiredServerGates") or "").replace("|", ";").split(";") if x}
        if "G6" not in required:
            errors.append(f"{rid}: G6 is not required")
            continue
        wid = str(row.get("WorkshopId") or "")
        source_proof = receipt.get("vessel_source_proof")
        generated_source_match = bool(
            isinstance(source_proof, dict)
            and source_proof.get("schema") == "qyz.g6.generated-vessel-source-proof.v1"
            and source_proof.get("pass") is True
            and str(source_proof.get("source_workshop_id") or "") == wid
            and str(source_proof.get("source_workshop_id") or "") == vessel_id
        )
        if wid and wid not in package_ids and not generated_source_match:
            errors.append(
                f"{rid}: WorkshopId {wid} is absent from receipt profile identity "
                "and no matching generated-vessel source proof is present"
            )
            continue
        if row.get("PrimaryRoute") == "fleet":
            if not vessel_id:
                errors.append(f"{rid}: fleet row requires vessel_workshop_id in receipt")
                continue
            if wid != vessel_id:
                errors.append(
                    f"{rid}: fleet row {wid} does not match live vessel receipt {vessel_id}"
                )
                continue

        before = row.get("G6_StationTransition", "")
        if before == "PASS_EXACT" and status == "PASS_PROFILE":
            errors.append(f"{rid}: refusing PASS_EXACT downgrade")
            continue
        if before not in {
            "PENDING", "STALE", "BLOCKED", "NOT_PROVEN", "UNKNOWN",
            "PASS_PROFILE", "PASS_EXACT",
        }:
            errors.append(f"{rid}: refusing unexpected existing G6 state {before!r}")
            continue

        evidence = row.get("Evidence") or ""
        if evidence_token not in evidence:
            row["Evidence"] = (evidence + (" | " if evidence else "") + evidence_token)
        row["G6_StationTransition"] = status
        targets.append({
            "registry_id": rid,
            "workshop_id": wid,
            "title": row.get("Title", ""),
            "primary_route": row.get("PrimaryRoute", ""),
            "before": before,
            "after": status,
        })

    report = {
        "schema": "qyz.g6.registry-apply.v1",
        "registry": str(args.registry),
        "receipt": str(args.receipt),
        "receipt_sha256": receipt_sha,
        "requested_rows": args.registry_ids,
        "updated_rows": targets,
        "errors": errors,
        "write_requested": args.write,
        "pass": not errors and bool(targets),
    }

    if errors:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2
    if not targets:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2

    if args.write:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        dest = args.out or args.registry
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(output.getvalue(), encoding="utf-8")
        report["written_to"] = str(dest)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
