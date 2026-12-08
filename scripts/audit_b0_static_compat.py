#!/usr/bin/env python3
"""Static exact-B0 definition/override audit against fresh public payloads.

Structural companion to runtime G0-G8. It verifies the archived 21-package
order, current public payload identity, private support resolution, active XML
parseability, and cross-package prefab identifiers. It awards no runtime gate.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "docs/preplay/collection/B0-exact-profile.xml"
SERVER = ROOT / "docs/preplay/collection/B0-server-evidence.json"
SUPPORT_ROOT = ROOT / "docs/preplay/localization/support"

DEF_TAGS = {
    "item", "affliction", "afflictionprefab", "character", "characterprefab",
    "humanprefab", "mission", "missionprefab", "eventprefab", "eventset",
    "job", "talent", "talenttree", "faction", "locationtype", "structure",
    "itemassembly", "levelobjectprefab", "upgradeprefab", "wreck",
    "beaconstation", "outpostmodule", "npcset", "mapcreature", "traitor",
    "randommission",
}
IGNORE_FILELIST_TAGS = {
    "text", "lua", "csharp", "uistyle", "sounds", "sprite",
    "serverexecutable", "clientexecutable",
}
TRUE = {"true", "1", "yes"}

FILE_KIND_DEF_TAGS = {
    "item": {"item"},
    "items": {"item"},
    "affliction": {"affliction", "afflictionprefab"},
    "afflictions": {"affliction", "afflictionprefab"},
    "character": {"character", "characterprefab", "humanprefab"},
    "characters": {"character", "characterprefab", "humanprefab"},
    "mission": {"mission", "missionprefab", "randommission"},
    "missions": {"mission", "missionprefab", "randommission"},
    "randomevents": {"eventprefab", "eventset"},
    "event": {"eventprefab", "eventset"},
    "events": {"eventprefab", "eventset"},
    "job": {"job"},
    "jobs": {"job"},
    "talent": {"talent", "talenttree"},
    "talents": {"talent", "talenttree"},
    "faction": {"faction"},
    "factions": {"faction"},
    "locationtype": {"locationtype"},
    "locationtypes": {"locationtype"},
    "structure": {"structure"},
    "structures": {"structure"},
    "itemassembly": {"itemassembly"},
    "levelobjectprefab": {"levelobjectprefab"},
    "upgradeprefab": {"upgradeprefab"},
    "wreck": {"wreck"},
    "beaconstation": {"beaconstation"},
    "outpostmodule": {"outpostmodule"},
    "npcset": {"npcset"},
    "mapcreature": {"mapcreature"},
    "traitor": {"traitor"},
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def tagname(tag):
    return tag.split("}")[-1].lower()


def truthy(value):
    return str(value or "").strip().lower() in TRUE


def profile_entries(path=PROFILE):
    raw = path.read_bytes()
    root = ET.fromstring(raw)
    entries = []
    for node in root:
        kind = tagname(node.tag)
        if kind == "vanilla":
            continue
        if kind not in {"workshop", "local"}:
            raise ValueError(f"unsupported profile entry: {node.tag}")
        rec = {"kind": kind, "name": node.attrib.get("name", "")}
        if kind == "workshop":
            wid = node.attrib.get("id", "")
            if not re.fullmatch(r"[1-9][0-9]{5,12}", wid):
                raise ValueError(f"invalid Workshop id: {wid!r}")
            rec["id"] = wid
        entries.append(rec)
    return raw, entries


def locate_workshop(wid, roots):
    for root in roots:
        p = root / wid
        if (p / "filelist.xml").is_file():
            return p
    raise FileNotFoundError(f"Workshop {wid} not found in supplied content roots")


def support_index(root=SUPPORT_ROOT):
    found = {}
    if not root.is_dir():
        return found
    for fl in sorted(root.rglob("filelist.xml")):
        try:
            x = ET.parse(fl).getroot()
        except ET.ParseError:
            continue
        name = x.attrib.get("name")
        if name:
            found.setdefault(name, []).append(fl.parent)
    return found


def safe_resolve(moddir, value):
    value = (value or "").replace("\\", "/")
    value = re.sub(r"^%ModDir%/?", "", value, flags=re.I)
    rel = PurePosixPath(value)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError(f"unsafe package path: {value!r}")
    return moddir.joinpath(*rel.parts)


def active_xml_files(moddir):
    root = ET.parse(moddir / "filelist.xml").getroot()
    rows = []
    seen = set()
    for node in root.iter():
        kind = tagname(node.tag)
        value = node.attrib.get("file")
        if not value or kind in IGNORE_FILELIST_TAGS:
            continue
        path = safe_resolve(moddir, value)
        if path.suffix.lower() != ".xml" or not path.is_file():
            continue
        key = path.resolve()
        if key in seen:
            continue
        seen.add(key)
        rows.append((kind, path))
    return rows


def collect_definitions(moddir, package, package_index):
    definitions = []
    errors = []
    for file_kind, path in active_xml_files(moddir):
        try:
            root = ET.parse(path).getroot()
        except (OSError, ET.ParseError) as exc:
            errors.append({
                "package": package,
                "file": path.relative_to(moddir).as_posix(),
                "error": type(exc).__name__,
            })
            continue

        def walk(node, inherited_override=False, definition_ancestor=False):
            tag = tagname(node.tag)
            override = (
                inherited_override
                or file_kind == "override"
                or tag == "override"
                or truthy(node.attrib.get("override"))
            )
            ident = node.attrib.get("identifier")
            is_definition = bool(ident and tag in DEF_TAGS)

            # Barotrauma prefab XML contains many nested nodes whose tag happens
            # to match a globally registered prefab type, e.g. <Affliction
            # identifier="bleeding"> inside an Item attack/status effect or
            # nested <Item identifier="steel"> references. Those are references
            # or scoped subobjects, not a second global prefab definition.
            #
            # For cross-package collision purposes, count only the outermost
            # definition node in a definition subtree. Container roots such as
            # <Items>, <Afflictions> and <Override> are not DEF_TAGS, so their
            # direct prefab children are still counted normally.
            allowed_tags = FILE_KIND_DEF_TAGS.get(file_kind)
            loader_kind_matches = allowed_tags is None or tag in allowed_tags
            if is_definition and not definition_ancestor and loader_kind_matches:
                definitions.append({
                    "key": [tag, ident.casefold()],
                    "tag": tag,
                    "identifier": ident,
                    "package_index": package_index,
                    "package": package,
                    "file": path.relative_to(moddir).as_posix(),
                    "explicit_override": bool(override),
                    "filelist_kind": file_kind,
                })

            child_definition_ancestor = definition_ancestor or is_definition
            for child in node:
                walk(child, override, child_definition_ancestor)

        # A <Character> file is itself one scoped character document. Its root
        # commonly identifies the species via speciesname rather than identifier,
        # while nested <Item identifier="alienblood"> / <Affliction ...> nodes are
        # inventory, blood, attack or status-effect references. They are not global
        # ItemPrefab/AfflictionPrefab registrations and must never participate in
        # cross-package identifier collision checks.
        walk(root, definition_ancestor=(file_kind == "character"))
    return definitions, errors


def collision_groups(definitions):
    grouped = defaultdict(list)
    for row in definitions:
        grouped[tuple(row["key"])].append(row)
    out = []
    for (tag, folded), occurrences in grouped.items():
        if len({x["package_index"] for x in occurrences}) < 2:
            continue
        occurrences = sorted(occurrences, key=lambda x: (x["package_index"], x["file"]))
        explicit = any(x["explicit_override"] for x in occurrences)
        out.append({
            "tag": tag,
            "identifier": occurrences[0]["identifier"],
            "packages": [x["package"] for x in occurrences],
            "occurrences": occurrences,
            "explicit_override_present": explicit,
            "classification": "EXPLICIT_OVERRIDE_PRESENT" if explicit else "DUPLICATE_NO_EXPLICIT_OVERRIDE",
        })
    return sorted(out, key=lambda x: (x["classification"], x["tag"], x["identifier"].casefold()))


def audit(content_roots, support_root=SUPPORT_ROOT):
    server = json.loads(SERVER.read_text(encoding="utf-8"))
    raw, entries = profile_entries()
    profile_hash = sha256_bytes(raw)
    if profile_hash != server.get("profile_sha256"):
        raise ValueError(f"exact B0 profile SHA mismatch: {profile_hash} != {server.get('profile_sha256')}")

    workshops = [x["id"] for x in entries if x["kind"] == "workshop"]
    locals_ = [x["name"] for x in entries if x["kind"] == "local"]
    if workshops != server.get("public_workshop_active"):
        raise ValueError("exact B0 public Workshop order differs from canonical server evidence")
    if locals_ != server.get("required_local_support_names_in_profile_order"):
        raise ValueError("exact B0 private-support order differs from canonical server evidence")
    if len(entries) != server.get("gameplay_mod_packages") or len(entries) != 21:
        raise ValueError("exact B0 package count is not canonical 21")

    supports = support_index(support_root)
    resolved = []
    definitions = []
    parse_errors = []
    for index, entry in enumerate(entries):
        if entry["kind"] == "workshop":
            moddir = locate_workshop(entry["id"], content_roots)
            package = {"kind": "workshop", "id": entry["id"], "name": entry["name"]}
        else:
            matches = supports.get(entry["name"], [])
            if len(matches) != 1:
                raise ValueError(f"private support {entry['name']!r} resolves to {len(matches)} package roots")
            moddir = matches[0]
            package = {"kind": "local", "name": entry["name"]}
        defs, errs = collect_definitions(moddir, package, index)
        definitions.extend(defs)
        parse_errors.extend(errs)
        try:
            filelist = (moddir / "filelist.xml").resolve().relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            filelist = str(moddir / "filelist.xml")
        resolved.append({**package, "profile_index": index, "filelist": filelist, "definition_count": len(defs)})

    collisions = collision_groups(definitions)
    unmanaged = [x for x in collisions if x["classification"] == "DUPLICATE_NO_EXPLICIT_OVERRIDE"]
    return {
        "schema": "qyz.b0-static-compat.v1",
        "scope": "Exact archived B0 21-package profile + fresh current public Workshop bytes + canonical private support sources. Static only; no G0-G8 or graphical-client credit.",
        "profile_sha256": profile_hash,
        "package_count": len(entries),
        "public_package_count": len(workshops),
        "private_support_count": len(locals_),
        "packages": resolved,
        "definition_count": len(definitions),
        "collision_group_count": len(collisions),
        "explicit_override_group_count": sum(x["explicit_override_present"] for x in collisions),
        "duplicate_without_explicit_override_count": len(unmanaged),
        "parse_error_count": len(parse_errors),
        "parse_errors": parse_errors,
        "collisions": collisions,
        "outcome": "PARSE_ERROR" if parse_errors else "REVIEW_REQUIRED" if unmanaged else "STATIC_COMPAT_CLEAN",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", type=Path, action="append", default=[])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--support-root", type=Path, default=SUPPORT_ROOT)
    ap.add_argument("--strict-unmanaged", action="store_true")
    args = ap.parse_args()
    if not args.content:
        ap.error("at least one --content root is required")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = audit(args.content, args.support_root)
    except Exception as exc:
        report = {
            "schema": "qyz.b0-static-compat.v1",
            "outcome": "FATAL_PRECHECK",
            "fatal_error_type": type(exc).__name__,
            "fatal_error": str(exc),
        }
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2

    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "profile_sha256": report["profile_sha256"],
        "package_count": report["package_count"],
        "definition_count": report["definition_count"],
        "collision_group_count": report["collision_group_count"],
        "duplicate_without_explicit_override_count": report["duplicate_without_explicit_override_count"],
        "parse_error_count": report["parse_error_count"],
        "outcome": report["outcome"],
    }, ensure_ascii=False, indent=2))
    if report["parse_error_count"]:
        return 2
    if args.strict_unmanaged and report["duplicate_without_explicit_override_count"]:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
