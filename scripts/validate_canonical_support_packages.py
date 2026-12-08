#!/usr/bin/env python3
from __future__ import annotations

import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUPPORT_ROOT = ROOT / "docs" / "preplay" / "localization" / "support"
REGISTRY = ROOT / "docs" / "governance" / "GLOBAL_MOD_REGISTRY.csv"

errors: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def load_registry() -> tuple[list[dict[str, str]], set[str]]:
    with REGISTRY.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    workshop_ids = {r.get("WorkshopId", "").strip() for r in rows if r.get("WorkshopId", "").strip()}
    return rows, workshop_ids


def resolve_mod_path(package_dir: Path, raw: str) -> Path | None:
    if not raw:
        return None
    norm = raw.replace("\\", "/")
    prefix = "%ModDir%/"
    if not norm.startswith(prefix):
        return None
    return package_dir / norm[len(prefix):]


def split_ids(raw: str) -> list[str]:
    return [x.strip() for x in re.split(r"[;,|]", raw or "") if x.strip()]


def main() -> int:
    if not SUPPORT_ROOT.is_dir():
        fail(f"missing canonical support root: {SUPPORT_ROOT}")
        return finish()

    registry, workshop_ids = load_registry()
    packages = sorted(p.parent for p in SUPPORT_ROOT.glob("*/filelist.xml"))
    if not packages:
        fail("no canonical support packages found")
        return finish()

    seen_package_names: set[str] = set()

    for package_dir in packages:
        rel_dir = package_dir.relative_to(ROOT).as_posix()
        filelist = package_dir / "filelist.xml"
        try:
            tree = ET.parse(filelist)
        except Exception as exc:
            fail(f"{rel_dir}: invalid filelist.xml: {exc}")
            continue

        root = tree.getroot()
        package_name = (root.attrib.get("name") or "").strip()
        gameversion = (root.attrib.get("gameversion") or "").strip()

        if not package_name:
            fail(f"{rel_dir}: contentpackage name is empty")
        elif package_name in seen_package_names:
            fail(f"{rel_dir}: duplicate canonical package name: {package_name}")
        else:
            seen_package_names.add(package_name)

        if not gameversion:
            fail(f"{rel_dir}: gameversion is empty")
        elif gameversion != "1.15.34.1":
            warn(f"{rel_dir}: canonical support declares gameversion={gameversion}, expected current line 1.15.34.1")

        bound = [
            r for r in registry
            if r.get("Kind") == "PRIVATE_SUPPORT"
            and (
                (package_name and r.get("Title", "").strip() == package_name)
                or rel_dir in r.get("Source", "")
                or rel_dir in r.get("Evidence", "")
            )
        ]
        if not bound:
            fail(f"{rel_dir}: no PRIVATE_SUPPORT row in GLOBAL_MOD_REGISTRY")
        else:
            for r in bound:
                if r.get("G0_Package") not in {"PASS_EXACT", "PASS_PROFILE"}:
                    fail(f"{rel_dir}: registry {r.get('RegistryId')} has G0_Package={r.get('G0_Package')}")

        depends_on_luacs = False
        for dep in root.findall(".//Dependency"):
            dep_ids = split_ids(dep.attrib.get("ids", ""))
            dep_names = (dep.attrib.get("names") or "").strip()
            if "2559634234" in dep_ids or "luacs" in dep_names.lower():
                depends_on_luacs = True
            if not dep_ids and not dep_names:
                fail(f"{rel_dir}: Dependency has neither ids nor names")
            for wid in dep_ids:
                if not wid.isdigit():
                    fail(f"{rel_dir}: nonnumeric dependency id: {wid}")
                elif wid not in workshop_ids:
                    warn(f"{rel_dir}: dependency Workshop {wid} has no global registry root row")

        # Canonical local support is parsed before dependency plugins are guaranteed
        # to have registered custom content types. The Beacons CN runtime probe
        # reproduced this exact failure with <Lua>; <Other> is the proven
        # behavior-neutral carrier that LuaCs discovers during script startup.
        if depends_on_luacs:
            lua_entries = [elem for elem in root.iter() if elem.tag.lower() == "lua"]
            if lua_entries:
                fail(
                    f"{rel_dir}: LuaCs-dependent canonical support must not use <Lua>; "
                    "use <Other file=...> for Lua/Autorun scripts to avoid content-type registration-order failure"
                )

        text_keys: set[str] = set()
        for elem in root.iter():
            raw = elem.attrib.get("file")
            if not raw:
                continue
            resolved = resolve_mod_path(package_dir, raw)
            if resolved is None:
                warn(f"{rel_dir}: external/non-ModDir file reference not statically checked: {raw}")
                continue
            if not resolved.is_file():
                fail(f"{rel_dir}: referenced local file missing: {raw}")
                continue
            if resolved.suffix.lower() == ".xml":
                try:
                    text_root = ET.parse(resolved).getroot()
                except Exception as exc:
                    fail(f"{rel_dir}: invalid referenced XML {raw}: {exc}")
                    continue
                if elem.tag.lower() == "text":
                    for override in text_root.findall(".//Override"):
                        for child in list(override):
                            key = child.tag
                            if key in text_keys:
                                fail(f"{rel_dir}: duplicate Text override key across package: {key}")
                            text_keys.add(key)

        validation = package_dir / "VALIDATION.json"
        if not validation.exists():
            warn(f"{rel_dir}: no VALIDATION.json (legacy canonical package)")

        print(
            f"PASS package={package_name!r} dir={rel_dir} "
            f"deps={len(root.findall('.//Dependency'))} text_override_keys={len(text_keys)} "
            f"registry_rows={len(bound)}"
        )

    return finish()


def finish() -> int:
    for msg in warnings:
        print(f"WARNING: {msg}")
    if errors:
        for msg in errors:
            print(f"ERROR: {msg}", file=sys.stderr)
        print(f"canonical support gate: FAIL errors={len(errors)} warnings={len(warnings)}", file=sys.stderr)
        return 1
    print(f"canonical support gate: PASS warnings={len(warnings)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
