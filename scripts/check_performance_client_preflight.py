#!/usr/bin/env python3
import argparse
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET


def local_name(tag: str) -> str:
    return tag.split("}")[-1]


def parse_canonical(path: pathlib.Path):
    root = ET.parse(path).getroot()
    workshop = {}
    local = set()
    for e in root:
        tag = local_name(e.tag).lower()
        if tag == "workshop" and e.attrib.get("id"):
            workshop[e.attrib["id"]] = e.attrib.get("name", "")
        elif tag == "local" and e.attrib.get("name"):
            local.add(e.attrib["name"])
    return workshop, local


def parse_contentpackage_file(path: pathlib.Path):
    try:
        root = ET.parse(path).getroot()
        if local_name(root.tag).lower() != "contentpackage":
            return {}
        return {
            "name": root.attrib.get("name", ""),
            "steamworkshopid": root.attrib.get("steamworkshopid", ""),
            "modversion": root.attrib.get("modversion", ""),
            "gameversion": root.attrib.get("gameversion", ""),
        }
    except Exception as exc:
        return {"parse_error": str(exc)}


def normalize_rel(path_text: str) -> str:
    return path_text.replace("\\", "/").strip()


def resolve_package_path(game_root: pathlib.Path, user_data: pathlib.Path, raw: str):
    norm = normalize_rel(raw)
    if norm.startswith("%UserDataDir%/"):
        return user_data / norm[len("%UserDataDir%/"):]
    if norm.startswith("%ModDir%/"):
        return None
    p = pathlib.Path(norm)
    if p.is_absolute():
        return p
    return game_root / pathlib.Path(norm.replace("/", pathlib.os.sep))


def parse_active(config: pathlib.Path, game_root: pathlib.Path, user_data: pathlib.Path):
    root = ET.parse(config).getroot()
    regular = None
    for node in root.iter():
        if local_name(node.tag).lower() == "regularpackages":
            regular = node
            break
    if regular is None:
        raise RuntimeError("regularpackages not found")

    rows = []
    for node in list(regular):
        if local_name(node.tag).lower() != "package":
            continue
        raw = node.attrib.get("path", "")
        norm = normalize_rel(raw)
        wid = ""
        m = re.search(r"(?:WorkshopMods/Installed|steamapps/workshop/content/602960)/(\d{9,10})(?:/|$)", norm, re.I)
        if m:
            wid = m.group(1)
        resolved = resolve_package_path(game_root, user_data, raw)
        meta = {}
        if resolved is not None and resolved.exists():
            meta = parse_contentpackage_file(resolved)
            wid = meta.get("steamworkshopid") or wid
        rows.append({
            "path": raw,
            "normalized_path": norm,
            "resolved": str(resolved) if resolved is not None else None,
            "exists": bool(resolved and resolved.exists()),
            "workshop_id": wid,
            "name": meta.get("name", ""),
            "modversion": meta.get("modversion", ""),
            "gameversion": meta.get("gameversion", ""),
            "parse_error": meta.get("parse_error"),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--canonical", required=True)
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--user-data", required=True)
    ap.add_argument(
        "--policy",
        default="projects/performance_freeze_2026-12-08/PERFORMANCE_COMPOSITION_POLICY_V1.json",
    )
    ap.add_argument("--out")
    ap.add_argument("--exact", action="store_true")
    args = ap.parse_args()

    config = pathlib.Path(args.config)
    canonical = pathlib.Path(args.canonical)
    game_root = pathlib.Path(args.game_root)
    user_data = pathlib.Path(args.user_data)

    canonical_workshop, canonical_local = parse_canonical(canonical)
    active = parse_active(config, game_root, user_data)
    active_ids = {x["workshop_id"] for x in active if x["workshop_id"]}
    active_names = {x["name"] for x in active if x["name"]}

    policy = json.loads(pathlib.Path(args.policy).read_text(encoding="utf-8-sig"))
    forbidden = {x["id"]: x for x in policy["forbidden_in_default"]}

    probe_rows = [
        x for x in active
        if "__V10_PROBE_SKIPGATE__" in x["normalized_path"]
        or x["name"] == "__V10 Offscreen Probe SkipGate__"
    ]
    missing_workshop = [
        {"id": wid, "name": name}
        for wid, name in canonical_workshop.items()
        if wid not in active_ids
    ]
    missing_local = sorted(name for name in canonical_local if name not in active_names)
    extra_workshop = [
        {"id": x["workshop_id"], "name": x["name"], "path": x["path"]}
        for x in active
        if x["workshop_id"] and x["workshop_id"] not in canonical_workshop
    ]
    extra_nonworkshop = [
        {"name": x["name"], "path": x["path"]}
        for x in active
        if (
            not x["workshop_id"]
            and x["name"]
            and x["name"] not in canonical_local
            and not x["normalized_path"].lower().startswith("dlc/")
        )
    ]
    forbidden_present = [
        {**forbidden[x["workshop_id"]], "path": x["path"]}
        for x in active
        if x["workshop_id"] in forbidden
    ]
    missing_files = [x for x in active if not x["exists"]]
    parse_errors = [x for x in active if x.get("parse_error")]

    failures = []
    if probe_rows:
        failures.append("active V10 automation probe contaminates client lifecycle/performance measurement")
    if missing_workshop or missing_local:
        failures.append("active client profile is missing canonical packages")
    if forbidden_present:
        failures.append("forbidden default performance candidate is active")
    if missing_files or parse_errors:
        failures.append("active package path is missing or unreadable")
    if args.exact and (extra_workshop or extra_nonworkshop):
        failures.append("active client profile contains noncanonical extra packages in --exact mode")

    result = {
        "schema_version": 1,
        "policy": "performance-client-preflight-v1",
        "config": str(config),
        "canonical": str(canonical),
        "pass": not failures,
        "failures": failures,
        "probe_contamination": probe_rows,
        "missing_workshop": missing_workshop,
        "missing_local": missing_local,
        "extra_workshop": extra_workshop,
        "extra_nonworkshop": extra_nonworkshop,
        "exact_mode": args.exact,
        "forbidden_present": forbidden_present,
        "missing_files": missing_files,
        "parse_errors": parse_errors,
        "active_count": len(active),
        "active": active,
        "notes": [
            "Extra non-performance packages are reported in normal mode so a canonical generated profile can be extended for a scoped diagnostic.",
            "Use --exact for promotion-quality efficacy A/B; exact mode rejects all noncanonical regular packages except built-in DLC paths."
        ],
    }
    body = json.dumps(result, ensure_ascii=False, indent=2)
    print(body)
    if args.out:
        p = pathlib.Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body + "\n", encoding="utf-8")
    return 0 if result["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
