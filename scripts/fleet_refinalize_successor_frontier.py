#!/usr/bin/env python3
"""Rebuild the successor frontier against the formally accepted 8-ship roster.

The historical V3 ranking is preserved. This script creates a temporary active-row
overlay from the accepted roster, then uses the existing frontier builder unchanged.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path("projects/latest_unrestricted_cn_2026-12-07")
FLEET = PROJECT / "fleet"
RANKING = FLEET / "final_complete/FLEET_STATIC_RANKING_V3.csv"
ACCEPTED = FLEET / "accepted_successor_v1/FLEET_ACCEPTED_SUCCESSOR_V1.csv"
COMBINED_RESULT = FLEET / "successor_combo_v1/RESULT.json"
BUILDER = Path("scripts/fleet_build_successor_frontier.py")
OUT = FLEET / "successor_frontier_v2"

def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)

def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--per-role", type=int, default=15)
    args = ap.parse_args()

    fields, ranking_rows = read_csv(RANKING)
    _, accepted_rows = read_csv(ACCEPTED)
    combined = json.loads(COMBINED_RESULT.read_text(encoding="utf-8"))
    if not combined.get("pass") or not combined.get("promotion_allowed"):
        raise SystemExit("combined full-V4 result is not accepted")

    by_key: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in ranking_rows:
        by_key.setdefault((row.get("WorkshopId", ""), row.get("SubName", "")), []).append(row)

    active_rows = []
    active_keys = set()
    for accepted in accepted_rows:
        key = (accepted["SourceWorkshopId"], accepted["Submarine"])
        matches = by_key.get(key, [])
        if len(matches) != 1:
            raise SystemExit(f"expected exactly one ranking row for accepted vessel {key}, got {len(matches)}")
        row = dict(matches[0])
        row["FleetRoleV2"] = accepted["FleetRole"]
        row["FinalBucket"] = "MAIN"
        row["FinalBucketReason"] = "accepted_successor_v1_active_index"
        row["MainEligibilityGate"] = "PASS"
        row["MainSelectionScore"] = accepted["MainSelectionScore"]
        row["PerformanceRisk"] = accepted["PerformanceRisk"]
        row["GameVersion"] = accepted["GameVersion"]
        row["LocalizationGate"] = accepted["Localization"]
        row["VisibleEnglishUIGate"] = "PASS"
        row["StaticRuntimeGate"] = "PASS_FULL_V4_SELECTED_ROUND"
        row["VisibleTextSamples"] = (
            "Generated Chinese deployment; visible-English literal count=0"
            if accepted["DeploymentPackageKind"] == "LOCAL_GENERATED_FROM_WORKSHOP"
            else row.get("VisibleTextSamples", "")
        )
        if accepted["DeploymentPackageKind"] == "LOCAL_GENERATED_FROM_WORKSHOP":
            row["RuntimeEvidenceFile"] = str(FLEET / "successor_combo_v1/RESULT.json")
            row["RuntimeEvidenceCommit"] = combined.get("tested_commit", "")
        if accepted["CarrierIntegrity"] == "PASS_4_OF_4_REAL_PLAYER_CRAFT":
            row["CarrierIntegrityGate"] = "PASS_4_OF_4_REAL_PLAYER_CRAFT"
            row["ResolvedLinkedCraftCount"] = "4"
            row["UnresolvedLinkedCraftCount"] = "0"
        active_rows.append(row)
        active_keys.add(key)

    if len(active_rows) != 8:
        raise SystemExit(f"accepted active roster has {len(active_rows)} rows, expected 8")

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    active_main_path = out / "FLEET_ACTIVE_MAIN_V1.csv"
    write_csv(active_main_path, fields, active_rows)

    with tempfile.TemporaryDirectory(prefix="fleet-frontier-v2-") as td:
        overlay = Path(td) / "FLEET_STATIC_RANKING_SUCCESSOR_V1.csv"
        overlay_rows = []
        for row in ranking_rows:
            key = (row.get("WorkshopId", ""), row.get("SubName", ""))
            if key in active_keys:
                # Replace stale pre-promotion row with the accepted active row.
                replacement = next(x for x in active_rows if (x["WorkshopId"], x["SubName"]) == key)
                overlay_rows.append(replacement)
            else:
                overlay_rows.append(row)
        write_csv(overlay, fields, overlay_rows)
        subprocess.run(
            [
                sys.executable, str(BUILDER),
                "--ranking", str(overlay),
                "--main", str(active_main_path),
                "--out-dir", str(out),
                "--per-role", str(args.per_role),
            ],
            check=True,
        )

    # Rename V1-named builder outputs; preserve the original historical V1 folder.
    (out / "FLEET_SUCCESSOR_FRONTIER_V1.csv").replace(out / "FLEET_SUCCESSOR_FRONTIER_V2.csv")
    (out / "FLEET_SUCCESSOR_FRONTIER_V1.md").replace(out / "FLEET_SUCCESSOR_FRONTIER_V2.md")
    (out / "FLEET_SUCCESSOR_STATUS_V1.json").replace(out / "FLEET_SUCCESSOR_STATUS_V2.json")

    md_path = out / "FLEET_SUCCESSOR_FRONTIER_V2.md"
    md_text = md_path.read_text(encoding="utf-8")
    md_path.write_text(md_text.replace("# Fleet successor frontier V1", "# Fleet successor frontier V2", 1), encoding="utf-8")

    status = json.loads((out / "FLEET_SUCCESSOR_STATUS_V2.json").read_text(encoding="utf-8"))
    status.update(
        {
            "schema": "fleet-successor-frontier-v2",
            "active_source": "SUCCESSOR_8SHIP_V1",
            "active_roster": str(ACCEPTED),
            "source_ranking": str(RANKING),
            "combined_runtime_evidence": str(COMBINED_RESULT),
            "active_ship_count": 8,
            "frontier_is_rebased_after_successor_promotion": True,
        }
    )
    (out / "FLEET_SUCCESSOR_STATUS_V2.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    manifest = {
        "schema": "fleet-successor-frontier-v2-manifest",
        "active_source": "SUCCESSOR_8SHIP_V1",
        "source_ranking": str(RANKING),
        "accepted_roster": str(ACCEPTED),
        "combined_runtime_evidence": str(COMBINED_RESULT),
        "active_main_rows": len(active_rows),
        "active_role_main_floor": status.get("current_role_main_floor", {}),
        "frontier_rows": status.get("frontier_rows", 0),
        "per_role": status.get("per_role", {}),
        "frontier_csv": str(out / "FLEET_SUCCESSOR_FRONTIER_V2.csv"),
        "frontier_markdown": str(out / "FLEET_SUCCESSOR_FRONTIER_V2.md"),
    }
    (out / "MANIFEST_V2.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
