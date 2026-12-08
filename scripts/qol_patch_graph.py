from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

LUA_ADD = re.compile(r"""Hook\.Add\s*\(\s*["']([^"']+)["']""", re.I | re.S)
LUA_PATCH3 = re.compile(
    r"""Hook\.Patch\s*\(\s*["']([^"']+)["']\s*,\s*["']([^"']+)["']\s*,\s*["']([^"']+)["']""",
    re.I | re.S,
)
LUA_PATCH2 = re.compile(
    r"""Hook\.Patch\s*\(\s*["']([^"']+)["']\s*,\s*["']([^"']+)["']""",
    re.I | re.S,
)

CS_PATTERNS = [
    re.compile(r"""HarmonyPatch\s*\(\s*typeof\s*\(\s*([A-Za-z0-9_.+<>]+)\s*\)\s*,\s*["']([^"']+)["']""", re.I | re.S),
    re.compile(r"""AccessTools\.(?:Method|DeclaredMethod)\s*\(\s*typeof\s*\(\s*([A-Za-z0-9_.+<>]+)\s*\)\s*,\s*["']([^"']+)["']""", re.I | re.S),
    re.compile(r"""typeof\s*\(\s*([A-Za-z0-9_.+<>]+)\s*\)\.GetMethod\s*\(\s*["']([^"']+)["']""", re.I | re.S),
]
CS_STRING_PATTERNS = [
    re.compile(r"""AccessTools\.(?:Method|DeclaredMethod)\s*\(\s*["']([A-Za-z0-9_.+<>]+):([^"']+)["']""", re.I | re.S),
]

HOT_METHODS = {
    "update", "draw", "start", "startround", "endround", "updateslot",
    "drawinputoverlay", "control", "controllocalplayer", "throwerror",
    "handleclienterror", "read", "remove", "createGUI".lower(),
}


def safe_name(root: Path, wid: str) -> str:
    fl = root / wid / "filelist.xml"
    if not fl.exists():
        return wid
    try:
        return ET.parse(fl).getroot().attrib.get("name") or wid
    except Exception:
        return wid


def read_text(path: Path) -> str:
    try:
        if path.stat().st_size > 4_000_000:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def add_target(targets: dict[str, set[str]], target: str, wid: str) -> None:
    target = " ".join(target.split())
    if target:
        targets.setdefault(target, set()).add(wid)


def scan_tree(root: Path, ids: list[str], decompiled: Path | None) -> dict:
    targets: dict[str, set[str]] = {}
    events: dict[str, set[str]] = {}
    target_evidence: dict[str, list[dict]] = collections.defaultdict(list)
    event_evidence: dict[str, list[dict]] = collections.defaultdict(list)

    for wid in ids:
        trees: list[tuple[str, Path]] = []
        live = root / wid
        if live.exists():
            trees.append(("package", live))
        if decompiled:
            dec = decompiled / wid
            if dec.exists():
                trees.append(("decompiled", dec))

        seen_files: set[tuple[str, str]] = set()
        for origin, tree in trees:
            for p in tree.rglob("*"):
                if not p.is_file() or p.suffix.lower() not in {".lua", ".cs"}:
                    continue
                key = (origin, str(p))
                if key in seen_files:
                    continue
                seen_files.add(key)
                text = read_text(p)
                if not text:
                    continue

                rel = p.relative_to(tree).as_posix()
                if p.suffix.lower() == ".lua":
                    spans = []
                    for m in LUA_PATCH3.finditer(text):
                        patch_id, typ, method = m.groups()
                        target = f"{typ}::{method}"
                        add_target(targets, target, wid)
                        target_evidence[target].append({"id": wid, "origin": origin, "file": rel, "kind": "LuaPatch", "patch_id": patch_id})
                        spans.append(m.span())
                    for m in LUA_PATCH2.finditer(text):
                        if any(a <= m.start() and m.end() <= b for a, b in spans):
                            continue
                        patch_id, typ = m.groups()
                        target = typ
                        add_target(targets, target, wid)
                        target_evidence[target].append({"id": wid, "origin": origin, "file": rel, "kind": "LuaPatchFallback", "patch_id": patch_id})
                    for m in LUA_ADD.finditer(text):
                        event = m.group(1)
                        events.setdefault(event, set()).add(wid)
                        event_evidence[event].append({"id": wid, "origin": origin, "file": rel})
                else:
                    for pat in CS_PATTERNS:
                        for m in pat.finditer(text):
                            typ, method = m.groups()
                            target = f"{typ}::{method}"
                            add_target(targets, target, wid)
                            target_evidence[target].append({"id": wid, "origin": origin, "file": rel, "kind": "CSharp"})
                    for pat in CS_STRING_PATTERNS:
                        for m in pat.finditer(text):
                            typ, method = m.groups()
                            target = f"{typ}::{method}"
                            add_target(targets, target, wid)
                            target_evidence[target].append({"id": wid, "origin": origin, "file": rel, "kind": "CSharpString"})

    names = {wid: safe_name(root, wid) for wid in ids}
    shared_targets = {
        t: sorted(ws) for t, ws in targets.items()
        if len(ws) > 1
    }
    shared_events = {
        e: sorted(ws) for e, ws in events.items()
        if len(ws) > 1
    }
    hot_targets = {
        t: sorted(ws) for t, ws in targets.items()
        if t.split("::")[-1].lower() in HOT_METHODS
    }

    return {
        "ids": ids,
        "names": names,
        "targets": {k: sorted(v) for k, v in sorted(targets.items())},
        "events": {k: sorted(v) for k, v in sorted(events.items())},
        "shared_targets": dict(sorted(shared_targets.items())),
        "shared_events": dict(sorted(shared_events.items())),
        "hot_targets": dict(sorted(hot_targets.items())),
        "target_evidence": {k: v for k, v in sorted(target_evidence.items())},
        "event_evidence": {k: v for k, v in sorted(event_evidence.items())},
    }


def markdown(data: dict) -> str:
    names = data["names"]
    def roots(ids):
        return ", ".join(f"{wid} {names.get(wid,wid)}" for wid in ids)

    lines = [
        "# QOL staging patch-target graph",
        "",
        f"Scanned roots: **{len(data['ids'])}**.",
        f"Unique exact/parsed method targets: **{len(data['targets'])}**.",
        f"Shared method targets across different Workshop roots: **{len(data['shared_targets'])}**.",
        f"Shared Lua Hook.Add events across different roots: **{len(data['shared_events'])}**.",
        "",
        "## Shared exact method targets",
        "",
    ]
    if data["shared_targets"]:
        for target, ids in data["shared_targets"].items():
            lines.append(f"- **{target}** — {roots(ids)}")
    else:
        lines.append("- none detected by the source/decompile parser")

    lines += ["", "## Shared Lua events", ""]
    if data["shared_events"]:
        for event, ids in data["shared_events"].items():
            lines.append(f"- **{event}** — {roots(ids)}")
    else:
        lines.append("- none detected")

    lines += ["", "## Lifecycle / hot-path targets", ""]
    for target, ids in data["hot_targets"].items():
        lines.append(f"- **{target}** — {roots(ids)}")

    lines += ["", "## All parsed targets by root", ""]
    by_root: dict[str, list[str]] = collections.defaultdict(list)
    for target, ids in data["targets"].items():
        for wid in ids:
            by_root[wid].append(target)
    for wid in data["ids"]:
        vals = sorted(by_root.get(wid, []))
        if not vals:
            continue
        lines += [f"### {wid} — {names.get(wid,wid)}", ""]
        lines += [f"- {x}" for x in vals]
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--ids-file", type=Path, required=True)
    ap.add_argument("--decompiled", type=Path)
    ap.add_argument("--json-out", type=Path, required=True)
    ap.add_argument("--md-out", type=Path, required=True)
    ns = ap.parse_args()

    ids = [x.strip() for x in ns.ids_file.read_text().splitlines() if x.strip()]
    data = scan_tree(ns.root, ids, ns.decompiled)
    ns.json_out.parent.mkdir(parents=True, exist_ok=True)
    ns.md_out.parent.mkdir(parents=True, exist_ok=True)
    ns.json_out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ns.md_out.write_text(markdown(data), encoding="utf-8")
    print(ns.md_out.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
