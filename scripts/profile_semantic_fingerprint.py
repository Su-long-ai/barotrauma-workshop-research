#!/usr/bin/env python3
"""Canonical semantic fingerprint for Barotrauma content-package profiles.

Raw XML SHA remains useful provenance, but G5/G6 workflows may serialize the same
ordered profile with byte differences. This tool fingerprints only the ordered,
release-relevant composition: entry type plus Workshop id/name or Local name.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import xml.etree.ElementTree as ET

def canonical(path: Path) -> dict:
    raw=path.read_bytes()
    root=ET.fromstring(raw)
    entries=[]
    for e in root:
        typ=e.tag.split("}")[-1]
        if typ=="Vanilla":
            entries.append({"type":"Vanilla"})
        elif typ=="Workshop":
            entries.append({"type":"Workshop","id":e.attrib.get("id",""),"name":e.attrib.get("name","")})
        elif typ=="Local":
            entries.append({"type":"Local","name":e.attrib.get("name","")})
        else:
            entries.append({"type":typ,"attrs":sorted(e.attrib.items())})
    payload={"entries":entries}
    encoded=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return {
        "schema":"qyz.profile-semantic-fingerprint.v1",
        "raw_sha256":hashlib.sha256(raw).hexdigest(),
        "semantic_sha256":hashlib.sha256(encoded).hexdigest(),
        "entry_count":len(entries),
        "entries":entries,
    }

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("profile",type=Path)
    ap.add_argument("--out",type=Path)
    args=ap.parse_args()
    d=canonical(args.profile)
    body=json.dumps(d,ensure_ascii=False,indent=2)+"\n"
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(body,encoding="utf-8")
    print(body,end="")
    return 0
if __name__=="__main__":raise SystemExit(main())
