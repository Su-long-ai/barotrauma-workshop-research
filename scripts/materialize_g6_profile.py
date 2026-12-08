#!/usr/bin/env python3
"""Materialize an exact G6 profile with immutable runtime identity."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import xml.etree.ElementTree as ET


def treehash(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    for f in sorted(x for x in path.rglob("*") if x.is_file()):
        h.update(f.relative_to(path).as_posix().encode())
        h.update(b"\0")
        with f.open("rb") as fh:
            for block in iter(lambda: fh.read(1024 * 1024), b""):
                h.update(block)
    return h.hexdigest()


def find_server_binary(root: pathlib.Path) -> pathlib.Path:
    for name in ("DedicatedServer.exe", "DedicatedServer"):
        p = root / name
        if p.exists() and p.is_file():
            return p
    raise SystemExit(f"no DedicatedServer(.exe) in {root}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True, type=pathlib.Path)
    ap.add_argument("--server-source", required=True, type=pathlib.Path)
    ap.add_argument("--workshop-root", required=True, type=pathlib.Path)
    ap.add_argument("--out-root", required=True, type=pathlib.Path)
    ap.add_argument("--identity-out", required=True, type=pathlib.Path)
    ap.add_argument("--local-root", action="append", default=[], type=pathlib.Path)
    ap.add_argument("--server-name", default="QYZ G6 Profile Gate")
    ap.add_argument("--auto-order", choices=("true", "false"), default="false")
    ap.add_argument("--game-version", default="1.15.34.1")
    ap.add_argument("--language", default="Simplified Chinese")
    ap.add_argument("--expected-profile-sha256", default="")
    args = ap.parse_args()

    profile_sha = hashlib.sha256(args.profile.read_bytes()).hexdigest()
    if args.expected_profile_sha256 and profile_sha != args.expected_profile_sha256:
        raise SystemExit(
            f"profile sha256 drift: expected={args.expected_profile_sha256} actual={profile_sha}"
        )

    root = args.out_root
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(args.server_source, root)
    localmods = root / "LocalMods"
    if localmods.exists():
        shutil.rmtree(localmods)
    localmods.mkdir(parents=True, exist_ok=True)

    localmap: dict[str, pathlib.Path] = {}
    for source_root in args.local_root:
        if not source_root.exists():
            continue
        for filelist in source_root.rglob("filelist.xml"):
            try:
                name = ET.parse(filelist).getroot().attrib.get("name", "")
            except Exception:
                continue
            if name:
                localmap[name] = filelist.parent

    regular: list[str] = []
    packages: list[dict] = []
    for elem in ET.parse(args.profile).getroot():
        tag = elem.tag.split("}")[-1]
        if tag == "Vanilla":
            continue
        if tag == "Workshop":
            wid = elem.attrib["id"]
            src = args.workshop_root / wid
            dst = localmods / wid
            if not src.exists():
                raise SystemExit(f"missing workshop root {wid}: {src}")
        elif tag == "Local":
            name = elem.attrib["name"]
            if name not in localmap:
                raise SystemExit(f"missing local package: {name}")
            src = localmap[name]
            dst = localmods / src.name
        else:
            continue

        shutil.copytree(src, dst, dirs_exist_ok=True)
        filelist = dst / "filelist.xml"
        if not filelist.exists():
            matches = list(dst.rglob("filelist.xml"))
            if len(matches) != 1:
                raise SystemExit(f"{src}: filelist count={len(matches)}")
            filelist = matches[0]
        rel = filelist.relative_to(root).as_posix()
        regular.append(rel)
        packages.append({
            "type": tag,
            "id": elem.attrib.get("id"),
            "name": elem.attrib.get("name", ""),
            "tree_sha256": treehash(src),
            "filelist": rel,
        })

    config = ET.Element("config", {
        "version": args.game_version,
        "language": args.language,
        "verboselogging": "false",
        "savedebugconsolelogs": "true",
        "autoordermodlist": args.auto_order,
    })
    cps = ET.SubElement(config, "contentpackages")
    ET.SubElement(cps, "corepackage", {"path": "Content/ContentPackages/Vanilla.xml"})
    regs = ET.SubElement(cps, "regularpackages")
    for rel in regular:
        ET.SubElement(regs, "package", {"path": rel, "enabled": "true"})
    tree = ET.ElementTree(config)
    ET.indent(tree, space="  ")
    tree.write(root / "config_player.xml", encoding="utf-8", xml_declaration=True)

    settings = ET.Element("serversettings", {
        "name": args.server_name,
        "ServerName": args.server_name,
        "IsPublic": "False",
        "password": "",
        "port": "27015",
        "queryport": "27016",
        "enableupnp": "false",
        "RequireAuthentication": "False",
        "StartWhenClientsReady": "False",
        "AllowSpectating": "True",
        "MaxPlayers": "8",
        "AutoRestart": "False",
    })
    stree = ET.ElementTree(settings)
    ET.indent(stree, space="  ")
    stree.write(root / "serversettings.xml", encoding="utf-8", xml_declaration=True)

    server_binary = find_server_binary(root)
    identity = {
        "schema": "qyz.g6.runtime-identity.v1",
        "game_version": args.game_version,
        "profile": str(args.profile),
        "profile_sha256": profile_sha,
        "server_binary": server_binary.name,
        "server_exe_sha256": hashlib.sha256(server_binary.read_bytes()).hexdigest(),
        "packages": packages,
    }
    args.identity_out.parent.mkdir(parents=True, exist_ok=True)
    args.identity_out.write_text(
        json.dumps(identity, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "schema": identity["schema"],
        "profile_sha256": profile_sha,
        "server_binary": server_binary.name,
        "server_exe_sha256": identity["server_exe_sha256"],
        "package_count": len(packages),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
