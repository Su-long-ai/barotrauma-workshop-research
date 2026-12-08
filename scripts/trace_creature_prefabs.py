#!/usr/bin/env python3
"""Read package XML declarations, character definitions, and event references; no game or Lua execution."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET


NEEDLES = ("Watcherold", "Charybdisdol")
MAX_XML = 32 * 1024 * 1024
KNOWN_CHARACTER = {"character", "characterfile", "characters", "characterconfig"}
CONDITIONAL = {"condition", "conditional", "dependencyconditional", "fileconditional", "optional", "conditionaloverride"}
REF = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(map(re.escape, NEEDLES)) + r")(?![A-Za-z0-9_])", re.I)


def local(s):
    return s.rsplit("}", 1)[-1].casefold()


def attrs(e):
    return {local(k): v for k, v in e.attrib.items()}


def parse(file):
    with file.open("rb") as r:
        raw = r.read(MAX_XML + 1)
    if len(raw) > MAX_XML:
        raise ValueError("XML exceeds inspection bound")
    return ET.fromstring(raw), hashlib.sha256(raw).hexdigest()


def elements(root, parents=()):
    yield root, parents
    for child in root:
        yield from elements(child, (*parents, root))


def tracked_xml(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*")
            if p.suffix.casefold() == ".xml" and p.is_file() and p.resolve().is_relative_to(root)}


def safe_ref(path, root):
    return path.resolve().is_relative_to(root)


def graph_inputs(args):
    if args.server:
        r = args.server.resolve()
        if not (r / "config_player.xml").is_file():
            raise ValueError("materialized server config not present")
        cfg, sha = parse(r / "config_player.xml")
        # Expected repository template: corepackage and regularpackages contain path entries.
        pkgs = cfg.find("contentpackages")
        if pkgs is None:
            raise ValueError("no materialized contentpackages in player config")
        found = []
        for node in list(pkgs) + list(pkgs.findall("regularpackages/package")):
            path = node.get("path")
            if not path:
                continue
            fp = (r / path.replace("\\", "/")).resolve()
            if not safe_ref(fp, r):
                raise ValueError("loaded package path escapes materialized server directory")
            found.append((path, fp, r, True))
        if not found:
            raise ValueError("no active filelists")
        return found, dict(source="materialized config_player.xml", config_sha256=sha, full_declared_runtime_config=True)
    found = []
    for p in args.package or []:
        p = p.resolve()
        fp = p / "filelist.xml" if p.is_dir() else p
        found.append((p.name, fp, p if p.is_dir() else p.parent, False))
    if not found:
        raise ValueError("provide --server or at least one --package")
    return found, dict(source="packages supplied, not proof of activation in a given run",
                       full_declared_runtime_config=False)


def inspect(inputs, scope):
    packages = []
    hits = {n: [] for n in NEEDLES}
    unresolved = []
    for package_slot, filelist, server, active_slot in inputs:
        if not filelist.is_file():
            unresolved.append(dict(slot=package_slot, path=filelist.name, reason="filelist not found"))
            continue
        root_dir = filelist.parent.resolve()
        # Direct vanilla filelist refers to Content/... from server root.
        is_vanilla = package_slot.casefold().startswith("content/")
        package_inventory_root = (server / "Content").resolve() if is_vanilla else root_dir
        physical = tracked_xml(package_inventory_root)
        fold_physical = defaultdict(list)
        for rel, fp in physical.items():
            fold_physical[rel.casefold()].append(fp)

        manifest, manifest_hash = parse(filelist)
        meta = attrs(manifest)
        row = dict(slot=package_slot, name=meta.get("name"), workshop_id=meta.get("steamworkshopid"),
                   game_version=meta.get("gameversion"), mod_version=meta.get("modversion"),
                   active_config_slot=active_slot, filelist_sha256=manifest_hash,
                   declared_dependencies=[], xml_scanned=0, declared_xml_paths=0, xml_parse_errors=0)
        packages.append(row)
        declarations = defaultdict(list)
        for element, parents in elements(manifest):
            tag, spec = local(element.tag), attrs(element)
            if tag == "dependency":
                row["declared_dependencies"].append({k: v for k, v in spec.items()
                                                      if k in {"ids", "names", "steamappids", "isoptional", "identifier", "order"}
                                                      and v})
            f = spec.get("file", "").replace("\\", "/")
            if not f.casefold().endswith(".xml"):
                continue
            condition_marks = [
                {"tag": local(node.tag), "conditions": dict((k, v) for k, v in attrs(node).items()
                                                          if k in {"condition", "conditions", "dependency",
                                                                   "dependencies", "type", "steamappids", "identifier"})}
                for node in (*parents, element) if local(node.tag) in CONDITIONAL or
                set(attrs(node)) & {"conditions", "condition", "steamappids", "optional"}
            ]
            row["declared_xml_paths"] += 1
            if f.casefold().startswith("%moddir%/"):
                dst = (root_dir / f[9:]).resolve()
            elif f.startswith("%"):
                unresolved.append(dict(slot=package_slot, path=f, type=tag, reason="external dependency token not assumed active"))
                continue
            elif f.startswith("Content/"):
                dst = (server / f).resolve()
            else:
                dst = (root_dir / f).resolve()
            if not safe_ref(dst, server) or not safe_ref(dst, package_inventory_root):
                unresolved.append(dict(slot=package_slot, path=f, type=tag, reason="not under the package being inspected"))
                continue
            if not dst.is_file():
                rel = dst.relative_to(package_inventory_root).as_posix()
                match = fold_physical[rel.casefold()]
                if match or REF.search(f) or tag in KNOWN_CHARACTER or "event" in tag:
                    unresolved.append(dict(slot=package_slot, path=f, type=tag, reason="declared path does not exist exactly",
                                           case_folded_candidates=[m.relative_to(package_inventory_root).as_posix() for m in match]))
                continue
            declarations[dst].append(dict(content_type=tag, manifest_path=f, conditional=condition_marks))

        for rel, file in physical.items():
            if file.resolve() == filelist.resolve():
                continue
            row["xml_scanned"] += 1
            try:
                doc, digest = parse(file)
            except (OSError, ET.ParseError, ValueError) as exc:
                row["xml_parse_errors"] += 1
                if file.resolve() in declarations:
                    unresolved.append(dict(slot=package_slot, path=rel, reason=str(exc)))
                continue
            dec = declarations[file.resolve()]
            for e, parents in elements(doc):
                es, tag = attrs(e), local(e.tag)
                for label, value in es.items():
                    for m in REF.finditer(value):
                        species = next(n for n in NEEDLES if n.casefold() == m.group(0).casefold())
                        first = bool(not parents or all(local(p.tag) in {"override", "characters", "content"} for p in parents))
                        # A spawn event's species attribute is not a character prefab definition.
                        if tag in KNOWN_CHARACTER and first and label in {"speciesname", "species", "name", "identifier"}:
                            kind = "character_definition"
                        elif any("event" in local(p.tag) or "spawn" in local(p.tag) for p in (*parents, e)):
                            kind = "event_or_spawn_reference"
                        else:
                            kind = "other_xml_reference"
                        ancestry = [local(p.tag) for p in (*parents, e)]
                        hits[species].append(dict(slot=package_slot, package=row["name"], xml_path=rel,
                                                  xml_sha256=digest, load_declarations=dec,
                                                  definitely_unconditional_slot=active_slot and bool(dec) and
                                                  any(not d["conditional"] for d in dec),
                                                  scope=kind, xml_tags=ancestry, attribute=label,
                                                  matched_identifier=m.group(0), value=value[:150],
                                                  xml_condition_elements=[local(p.tag) for p in (*parents, e) if local(p.tag) in CONDITIONAL]))
            if file.stem.casefold() in {s.casefold() for s in NEEDLES} and local(doc.tag) in KNOWN_CHARACTER:
                species = next(n for n in NEEDLES if n.casefold() == file.stem.casefold())
                reported = any(hit["slot"] == package_slot and hit["xml_path"] == rel and
                               hit["scope"] == "character_definition" for hit in hits[species])
                if not reported:
                    hits[species].append(dict(slot=package_slot, package=row["name"], xml_path=rel, xml_sha256=digest,
                                              load_declarations=dec, definitely_unconditional_slot=active_slot and bool(dec)
                                              and any(not d["conditional"] for d in dec),
                                              scope="character_named_file_only", xml_tags=[local(doc.tag)]))

    return dict(schema="qyz.prefab.source-trace.v1", scope=scope, packages=packages, references=hits,
                unresolved_declared_paths=unresolved,
                limitation="Only known directly declared XMLs are classified active. Cross-package aliases, runtime Lua-generated content and DLC not mounted in the exact candidate are not inferred.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--server", type=Path)
    g.add_argument("--package", type=Path, action="append")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    result = inspect(*graph_inputs(a))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"packages": len(result["packages"]),
                      "trace_count": {k: len(v) for k, v in result["references"].items()},
                      "unresolved": len(result["unresolved_declared_paths"])}, ensure_ascii=True))


if __name__ == "__main__":
    main()

