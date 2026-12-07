from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

HOOK_PATTERNS = [
    re.compile(r"Hook\.(?:Add|Patch)\s*\(\s*[\"']([^\"']+)", re.I),
    re.compile(r"Hook\.Patch\s*\(\s*[\"']([^\"']+)[\"']\s*,\s*[\"']([^\"']+)", re.I),
]
HARMONY_PATTERNS = [
    re.compile(r"\[\s*HarmonyPatch\s*\(([^\)]{1,400})\)\s*\]", re.I),
    re.compile(r"harmony\.Patch\s*\(([^\)]{1,500})\)", re.I),
]
INTERESTING_TAGS = {
    "character", "characterspecies", "mission", "monsterMission".lower(),
    "eventset", "randomevent", "monsterevent", "npcset", "item",
    "affliction", "statusEffect".lower(), "talent", "job", "faction",
    "locationtype", "upgradecategory", "upgradeprefab",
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
        hooks = []
        for pattern in HOOK_PATTERNS:
            for m in pattern.finditer(text):
                value = "::".join(x for x in m.groups() if x)
                hooks.append(value)
        out["lua_hooks"] = sorted(set(hooks))
    elif path.suffix.lower() == ".cs":
        patches = []
        for pattern in HARMONY_PATTERNS:
            patches.extend(m.group(1).strip() for m in pattern.finditer(text))
        out["harmony_patches"] = sorted(set(patches))
    return out


def scan_xml(path: Path, root: Path) -> tuple[list[dict], dict | None, str | None]:
    try:
        tree = ET.parse(path)
    except (ET.ParseError, OSError) as exc:
        return [], None, str(exc)

    doc = tree.getroot()
    manifest = None
    tag = doc.tag.split("}")[-1].lower()
    if tag in {"contentpackage", "contentpackages"} or path.name.lower() in {"filelist.xml", "contentpackage.xml"}:
        manifest = {
            "path": rel(path, root),
            "root_tag": doc.tag.split("}")[-1],
            "attributes": dict(doc.attrib),
        }
        deps = []
        for e in doc.iter():
            et = e.tag.split("}")[-1].lower()
            if "depend" in et or "package" in et:
                if e is doc:
                    continue
                if e.attrib:
                    deps.append({"tag": e.tag.split("}")[-1], "attributes": dict(e.attrib)})
        if deps:
            manifest["dependency_like_nodes"] = deps[:500]

    identifiers = []
    for e in doc.iter():
        attrs = {k.lower(): v for k, v in e.attrib.items()}
        ident = attrs.get("identifier")
        if not ident:
            continue
        etag = e.tag.split("}")[-1]
        identifiers.append(
            {
                "tag": etag,
                "identifier": ident,
                "path": rel(path, root),
                "override": attrs.get("override"),
                "name": attrs.get("name"),
                "interesting": etag.lower() in INTERESTING_TAGS,
            }
        )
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
            if any(k in hooks for k in ("lua_hooks", "harmony_patches", "error", "skipped")):
                hook_files.append(hooks)
        elif low == ".dll":
            binaries.append({"path": rp, "size": p.stat().st_size, "sha256": sha256(p)})

    interesting = [x for x in identifiers if x["interesting"]]
    overrides = [x for x in identifiers if str(x.get("override") or "").lower() in {"true", "1"}]
    lua_hook_count = sum(len(x.get("lua_hooks", [])) for x in hook_files)
    harmony_count = sum(len(x.get("harmony_patches", [])) for x in hook_files)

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
        "override_identifier_count": len(overrides),
        "lua_hook_count": lua_hook_count,
        "harmony_patch_count": harmony_count,
        "dll_count": len(binaries),
        "identifiers": identifiers,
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
        "interesting_identifier_count", "override_identifier_count",
        "lua_hook_count", "harmony_patch_count", "dll_count",
    ]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
