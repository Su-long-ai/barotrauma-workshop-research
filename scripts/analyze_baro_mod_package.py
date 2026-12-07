from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

LUA_ADD = re.compile(r"""Hook\.Add\s*\(\s*["']([^"']+)["']""", re.I | re.S)
LUA_PATCH_3 = re.compile(
    r"""Hook\.Patch\s*\(\s*["']([^"']+)["']\s*,\s*["']([^"']+)["']\s*,\s*["']([^"']+)["']""",
    re.I | re.S,
)
LUA_PATCH_2 = re.compile(
    r"""Hook\.Patch\s*\(\s*["']([^"']+)["']\s*,\s*["']([^"']+)["']""",
    re.I | re.S,
)
HARMONY_RAW = [
    re.compile(r"\[\s*HarmonyPatch\s*\(([^\)]{1,500})\)\s*\]", re.I | re.S),
    re.compile(r"harmony\.Patch\s*\(([^\)]{1,700})\)", re.I | re.S),
]
CS_ACCESS_METHOD = re.compile(
    r"""AccessTools\.Method\s*\(\s*typeof\s*\(\s*([A-Za-z0-9_.+<>]+)\s*\)\s*,\s*["']([^"']+)["']""",
    re.I | re.S,
)
CS_HARMONY_METHOD = re.compile(
    r"""HarmonyPatch\s*\(\s*typeof\s*\(\s*([A-Za-z0-9_.+<>]+)\s*\)\s*,\s*["']([^"']+)["']""",
    re.I | re.S,
)

INTERESTING_TAGS = {
    "character", "characterspecies", "mission", "monstermission",
    "eventset", "randomevent", "monsterevent", "scriptedevent",
    "npcset", "item", "affliction", "talent", "job", "faction",
    "locationtype", "upgradecategory", "upgradeprefab",
}
WRAPPER_TAGS = {
    "items", "characters", "characterspecies", "missions", "eventsets",
    "randomevents", "monsterevents", "npcsets", "afflictions", "talents",
    "jobs", "factions", "locationtypes", "upgradecategories", "upgrades",
    "overrides", "override",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def scan_text_hooks(path: Path, root: Path) -> dict:
    try:
        if path.stat().st_size > 2_000_000:
            return {"path": rel(path, root), "skipped": "text file >2MB"}
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"path": rel(path, root), "error": str(exc)}

    out = {"path": rel(path, root)}
    if path.suffix.lower() == ".lua":
        events = sorted(set(m.group(1) for m in LUA_ADD.finditer(text)))
        triples = []
        triple_spans = set()
        for m in LUA_PATCH_3.finditer(text):
            triples.append({
                "patch_id": m.group(1),
                "type": m.group(2),
                "method": m.group(3),
                "target": f"{m.group(2)}::{m.group(3)}",
            })
            triple_spans.add(m.span())

        fallback = []
        for m in LUA_PATCH_2.finditer(text):
            if any(a <= m.start() and m.end() <= b for a, b in triple_spans):
                continue
            fallback.append({
                "patch_id": m.group(1),
                "type": m.group(2),
                "method": "",
                "target": m.group(2),
            })

        patch_map = {}
        for p in triples + fallback:
            key = (p["patch_id"], p["type"], p["method"])
            patch_map[key] = p
        patches = sorted(patch_map.values(), key=lambda x: (x["type"].lower(), x["method"].lower(), x["patch_id"].lower()))
        out["lua_events"] = events
        out["lua_patch_targets"] = patches
        out["lua_hooks"] = sorted(set(events + [
            "::".join(x for x in (p["patch_id"], p["type"], p["method"]) if x)
            for p in patches
        ]))
    elif path.suffix.lower() == ".cs":
        raw = []
        for pattern in HARMONY_RAW:
            raw.extend(" ".join(m.group(1).split()) for m in pattern.finditer(text))
        methods = {}
        for pattern in (CS_ACCESS_METHOD, CS_HARMONY_METHOD):
            for m in pattern.finditer(text):
                typ, method = m.group(1), m.group(2)
                methods[(typ, method)] = {
                    "type": typ,
                    "method": method,
                    "target": f"{typ}::{method}",
                }
        out["harmony_patches"] = sorted(set(raw))
        out["csharp_method_targets"] = sorted(methods.values(), key=lambda x: (x["type"].lower(), x["method"].lower()))
    return out


def scan_xml(path: Path, root: Path) -> tuple[list[dict], dict | None, str | None]:
    try:
        tree = ET.parse(path)
    except (ET.ParseError, OSError) as exc:
        return [], None, str(exc)

    doc = tree.getroot()
    manifest = None
    root_tag = doc.tag.split("}")[-1]
    if root_tag.lower() in {"contentpackage", "contentpackages"} or path.name.lower() in {"filelist.xml", "contentpackage.xml"}:
        manifest = {
            "path": rel(path, root),
            "root_tag": root_tag,
            "attributes": dict(doc.attrib),
        }
        deps = []
        for e in doc.iter():
            et = e.tag.split("}")[-1].lower()
            if ("depend" in et or "package" in et) and e is not doc and e.attrib:
                deps.append({"tag": e.tag.split("}")[-1], "attributes": dict(e.attrib)})
        if deps:
            manifest["dependency_like_nodes"] = deps[:500]

    identifiers = []

    def visit(e: ET.Element, depth: int, parent_tag: str | None) -> None:
        attrs = {k.lower(): v for k, v in e.attrib.items()}
        ident = attrs.get("identifier")
        etag = e.tag.split("}")[-1]
        low = etag.lower()
        if ident:
            is_interesting = low in INTERESTING_TAGS
            parent_low = (parent_tag or "").lower()
            definition_candidate = bool(
                is_interesting
                and (
                    depth == 0
                    or depth == 1
                    or (depth <= 2 and parent_low in {"override", "overrides"})
                    or str(attrs.get("override") or "").lower() in {"true", "1"}
                )
            )
            identifiers.append({
                "tag": etag,
                "identifier": ident,
                "path": rel(path, root),
                "override": attrs.get("override"),
                "name": attrs.get("name"),
                "interesting": is_interesting,
                "depth": depth,
                "parent_tag": parent_tag,
                "definition_candidate": definition_candidate,
            })
        for child in list(e):
            visit(child, depth + 1, etag)

    visit(doc, 0, None)
    return identifiers, manifest, None


def analyze(root: Path, workshop_id: str) -> dict:
    root = root.resolve()
    files = sorted(p for p in root.rglob("*") if p.is_file())
    ext_counts = collections.Counter((p.suffix.lower() or "<none>") for p in files)
    category_counts = collections.Counter()
    identifiers = []
    manifests = []
    parse_errors = []
    hook_files = []
    binaries = []

    for p in files:
        low = p.suffix.lower()
        rp = rel(p, root)

        for needle, label in [
            ("character", "character"),
            ("event", "event"),
            ("mission", "mission"),
            ("npc", "npc"),
            ("item", "item"),
            ("affliction", "affliction"),
            ("submarine", "submarine"),
            ("localization", "localization"),
            ("text", "text"),
        ]:
            if needle in rp.lower():
                category_counts[label] += 1

        if low == ".xml":
            found, manifest, error = scan_xml(p, root)
            identifiers.extend(found)
            if manifest:
                manifests.append(manifest)
            if error:
                parse_errors.append({"path": rp, "error": error})
        elif low in {".lua", ".cs"}:
            hooks = scan_text_hooks(p, root)
            if any(k in hooks for k in (
                "lua_hooks", "lua_patch_targets", "csharp_method_targets",
                "harmony_patches", "error", "skipped"
            )):
                hook_files.append(hooks)
        elif low == ".dll":
            binaries.append({"path": rp, "size": p.stat().st_size, "sha256": sha256(p)})

    interesting = [x for x in identifiers if x["interesting"]]
    definitions = [x for x in identifiers if x.get("definition_candidate")]
    overrides = [x for x in definitions if str(x.get("override") or "").lower() in {"true", "1"}]
    lua_hook_count = sum(len(x.get("lua_hooks", [])) for x in hook_files)
    lua_patch_target_count = sum(len(x.get("lua_patch_targets", [])) for x in hook_files)
    harmony_count = sum(len(x.get("harmony_patches", [])) for x in hook_files)
    csharp_method_target_count = sum(len(x.get("csharp_method_targets", [])) for x in hook_files)

    return {
        "workshop_id": workshop_id,
        "root": str(root),
        "file_count": len(files),
        "total_bytes": sum(p.stat().st_size for p in files),
        "extension_counts": dict(sorted(ext_counts.items())),
        "category_path_counts": dict(sorted(category_counts.items())),
        "manifests": manifests,
        "identifier_count": len(identifiers),
        "interesting_identifier_count": len(interesting),
        "definition_candidate_count": len(definitions),
        "override_identifier_count": len(overrides),
        "lua_hook_count": lua_hook_count,
        "lua_patch_target_count": lua_patch_target_count,
        "harmony_patch_count": harmony_count,
        "csharp_method_target_count": csharp_method_target_count,
        "dll_count": len(binaries),
        "identifiers": identifiers,
        "definitions": definitions,
        "overrides": overrides,
        "hook_files": hook_files,
        "binaries": binaries,
        "xml_parse_errors": parse_errors,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--workshop-id", required=True)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    result = analyze(args.root, args.workshop_id)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in [
        "workshop_id", "file_count", "total_bytes", "identifier_count",
        "interesting_identifier_count", "definition_candidate_count",
        "override_identifier_count", "lua_hook_count", "lua_patch_target_count",
        "harmony_patch_count", "csharp_method_target_count", "dll_count",
    ]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
