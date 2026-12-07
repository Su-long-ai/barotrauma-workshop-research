#!/usr/bin/env python3
import argparse
import csv
import json
import pathlib

FIELDS = [
    "mapentity_updateall", "item_update", "start_round", "end_round",
    "gamescreen_update", "character_update_all", "character_update",
    "gameserver_update", "server_read_input", "client_write_ingame",
    "server_peer_update", "network", "parallel", "lifecycle",
    "harmony", "harmony_prefix", "harmony_transpiler", "patch_declaration",
]

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def package_meta(data):
    cps = data.get("contentpackages") or []
    return cps[0] if cps else {}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args()

    root = pathlib.Path(args.dir)
    rows = []
    for path in sorted(root.glob("*.json")):
        if path.name in {"RESULT.json", "REGRESSION_POLICY.json", "HOTPATH_MATRIX.json"}:
            continue
        data = load(path)
        label = data.get("label") or path.stem
        if label.startswith("vanilla_"):
            continue
        meta = package_meta(data)
        summary = data.get("summary") or {}
        row = {
            "label": label,
            "name": meta.get("name"),
            "modversion": meta.get("modversion"),
            "gameversion": meta.get("gameversion"),
            "expected_workshop_id": data.get("expected_workshop_id"),
            "steamworkshopid": meta.get("steamworkshopid"),
            "identity_match": all(x.get("match", True) for x in (data.get("identity_checks") or [])),
            "file_count": data.get("file_count"),
            "dll_count": data.get("dll_count"),
            "audit_error": data.get("audit_error"),
        }
        for field in FIELDS:
            row[field] = int(summary.get(field, 0) or 0)
        rows.append(row)

    csv_path = pathlib.Path(args.csv)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    cols = [
        "label", "name", "modversion", "gameversion", "expected_workshop_id", "steamworkshopid",
        "identity_match", "file_count", "dll_count", "audit_error", *FIELDS
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    hot = {
        "schema_version": 1,
        "fields": FIELDS,
        "rows": rows,
        "overlap_groups": {
            "global_update": [r["label"] for r in rows if r["mapentity_updateall"] or r["item_update"]],
            "round_lifecycle": [r["label"] for r in rows if r["start_round"] or r["end_round"] or r["lifecycle"]],
            "network_server": [r["label"] for r in rows if r["network"] or r["client_write_ingame"] or r["server_read_input"] or r["gameserver_update"]],
            "parallel": [r["label"] for r in rows if r["parallel"]],
            "render_or_game_screen": [r["label"] for r in rows if r["gamescreen_update"]],
        },
    }
    pathlib.Path(args.json).write_text(json.dumps(hot, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
