#!/usr/bin/env python3
"""Fail-closed compatibility patch for XCOM:TFTA on Barotrauma 1.15.34.1.

This script never edits the Workshop package in place. It copies the package to an
output directory and applies only source-level compatibility migrations whose old
forms are asserted exactly once.
"""
from __future__ import annotations
import argparse, json, pathlib, shutil, sys

def replace_exact(text: str, old: str, new: str, label: str):
    n=text.count(old)
    if n != 1:
        raise RuntimeError(f"{label}: expected exactly one old form, found {n}")
    return text.replace(old,new,1), n

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("output")
    ap.add_argument("--report", required=True)
    args=ap.parse_args()
    src=pathlib.Path(args.source)
    out=pathlib.Path(args.output)
    if not (src/"filelist.xml").exists():
        raise SystemExit(f"not an XCOM package root: {src}")
    if out.exists(): shutil.rmtree(out)
    shutil.copytree(src,out)

    rel=pathlib.Path("CSharp/Shared/CosmeticProstheticPrototype.cs")
    p=out/rel
    text=p.read_text(encoding="utf-8-sig")
    changes=[]

    old="""#if CLIENT
using System.Linq;
#endif"""
    new="using System.Linq;"
    text,_=replace_exact(text,old,new,"server LINQ import")
    changes.append({
        "file":str(rel),"kind":"compile_compat",
        "old":"CLIENT-only System.Linq import",
        "new":"System.Linq imported on both server and client",
        "reason":"server-side CanBePutInSlot postfix calls IEnumerable.Any"
    })

    old="nameof(Inventory.IsLimbIntactForSlot)"
    new='"IsLimbIntactForSlot"'
    text,_=replace_exact(text,old,new,"removed intact-limb helper")
    changes.append({
        "file":str(rel),"kind":"fail_closed_optional_hook",
        "old":"compile-time reference to removed Inventory.IsLimbIntactForSlot",
        "new":"string reflection lookup; hook is skipped when current API has no such method",
        "reason":"1.15.34.1 removed the helper; CharacterInventory.CanBePutInSlot now directly checks intact prosthetic limbs"
    })

    p.write_text(text,encoding="utf-8")
    report={
        "source":str(src),"output":str(out),
        "target":"Barotrauma 1.15.34.1",
        "changes":changes,
        "safety":{
            "workshop_modified":False,
            "gameplay_semantics_invented":False,
            "obsolete_hook_behavior":"skipped only when target method is absent"
        }
    }
    rp=pathlib.Path(args.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
