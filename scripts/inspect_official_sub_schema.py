#!/usr/bin/env python3
"""Inspect Barotrauma .sub files without preserving third-party ship contents.

The report intentionally keeps only metadata, tag/attribute shapes, counts and
small serialization samples needed to build our own submarine from scratch.
It drops preview images and does not emit the full decompressed XML.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import urllib.request
import xml.etree.ElementTree as ET


SAMPLE_TAGS = ("Structure", "Item", "Hull", "Gap", "WayPoint", "LinkedSubmarine")
DROP_ATTRS = {"previewimage"}


def clean_attrs(attrs: dict[str, str], *, keep_position: bool = False) -> dict[str, str]:
    out: dict[str, str] = {}
    for key, value in attrs.items():
        if key.lower() in DROP_ATTRS:
            continue
        lk = key.lower()
        if not keep_position and lk in {"rect", "pos", "position", "rotation", "scale"}:
            continue
        # Avoid huge inline payloads in any future format changes.
        if len(value) > 512:
            out[key] = f"<omitted:{len(value)} chars>"
        else:
            out[key] = value
    return out


def inspect_sub(path: pathlib.Path, source: str) -> dict:
    raw = path.read_bytes()
    xml_bytes = gzip.decompress(raw)
    root = ET.fromstring(xml_bytes)

    counts = collections.Counter()
    attr_names: dict[str, set[str]] = collections.defaultdict(set)
    identifiers = collections.Counter()
    samples: dict[str, list[dict]] = {tag: [] for tag in SAMPLE_TAGS}

    for elem in root.iter():
        counts[elem.tag] += 1
        attr_names[elem.tag].update(elem.attrib.keys())
        ident = elem.attrib.get("identifier")
        if ident:
            identifiers[ident] += 1
        if elem.tag in samples and len(samples[elem.tag]) < 3:
            # One position-bearing sample per serialization type is useful to
            # reproduce syntax, but never dump the whole official layout.
            samples[elem.tag].append({
                "attrs": clean_attrs(elem.attrib, keep_position=True),
                "child_tags": [child.tag for child in list(elem)[:12]],
            })

    root_attrs = clean_attrs(root.attrib)
    required = root.attrib.get("requiredcontentpackages", "")

    return {
        "source": source,
        "compressed_sha256": hashlib.sha256(raw).hexdigest(),
        "compressed_bytes": len(raw),
        "decompressed_bytes": len(xml_bytes),
        "root_tag": root.tag,
        "root_attributes_without_preview": root_attrs,
        "required_content_packages": [x.strip() for x in required.split(",") if x.strip()],
        "element_counts": dict(sorted(counts.items())),
        "attribute_names_by_tag": {k: sorted(v) for k, v in sorted(attr_names.items())},
        "top_prefab_identifiers": identifiers.most_common(80),
        "serialization_samples": samples,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", action="append", required=True, help="NAME=URL or NAME=local_path")
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    out_path = pathlib.Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cache = out_path.parent / "_official_sub_cache"
    cache.mkdir(parents=True, exist_ok=True)

    reports = []
    for spec in args.source:
        name, loc = spec.split("=", 1)
        if loc.startswith(("https://", "http://")):
            target = cache / f"{name}.sub"
            urllib.request.urlretrieve(loc, target)
        else:
            target = pathlib.Path(loc)
        reports.append(inspect_sub(target, loc))

    payload = {
        "schema": "qyz.official-sub-schema-report.v1",
        "notice": "Schema/statistics only; full official .sub XML is intentionally not retained.",
        "reports": reports,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "output": str(out_path),
        "ships": [r["source"] for r in reports],
        "sizes": [r["compressed_bytes"] for r in reports],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
