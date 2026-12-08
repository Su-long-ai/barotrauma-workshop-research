#!/usr/bin/env python3
"""Disable only Enhanced Pirates ShipCommandTweaks in a temporary CI package copy."""
import argparse,json,pathlib,hashlib

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    p=a.root/"Lua/PirateAI/Main.lua"
    s=p.read_text(encoding="utf-8")
    old='safeEnable("ShipCommandTweaks", ShipCommandTweaks.Enable)'
    new='print("[HOSTILE_TEST] ShipCommandTweaks disabled for exception isolation")'
    n=s.count(old)
    if n!=1:
        raise SystemExit(f"expected one ShipCommandTweaks.Enable registration, found {n}")
    before=hashlib.sha256(p.read_bytes()).hexdigest()
    s=s.replace(old,new)
    p.write_text(s,encoding="utf-8")
    after=hashlib.sha256(p.read_bytes()).hexdigest()
    rec={"file":"Lua/PirateAI/Main.lua","replacements":n,"before":before,"after":after,
         "disabled_module":"ShipCommandTweaks","test_only":True,"pass":True}
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,indent=2),encoding="utf-8")
    print(json.dumps(rec,indent=2))

if __name__=="__main__":
    main()
