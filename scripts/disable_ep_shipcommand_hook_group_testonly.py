#!/usr/bin/env python3
"""Test-only bisection: remove selected direct ShipCommandTweaks Hook.Patch registrations."""
import argparse, hashlib, json, pathlib, re

ALLOWED={"1","2","3","4","7","8","9"}

def remove_direct_hook(source: str, hook_num: str):
    hook_id=f"PirateAI.ShipCommandTweaks.{hook_num}"
    pattern=re.compile(
        r'\n    Hook\.Patch\("' + re.escape(hook_id) + r'".*?'
        r'\n    end, Hook\.HookMethodType\.(?:Before|After)\)\n',
        re.S,
    )
    out,n=pattern.subn(
        f'\n    -- HOSTILE_TEST: removed {hook_id} registration for matched campaign bisection\n',
        source,count=1,
    )
    if n!=1:
        raise SystemExit(f"{hook_id}: expected exactly one direct Hook.Patch block, removed {n}")
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--hooks",required=True,help="comma-separated hook numbers, e.g. 1,2,3,4")
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    hooks=[x.strip() for x in a.hooks.split(",") if x.strip()]
    bad=[x for x in hooks if x not in ALLOWED]
    if not hooks or bad:
        raise SystemExit(f"invalid hook set hooks={hooks} bad={bad}")
    p=a.root/"Lua/PirateAI/ShipCommandTweaks.lua"
    before=hashlib.sha256(p.read_bytes()).hexdigest()
    s=p.read_text(encoding="utf-8")
    removed=[]
    for h in hooks:
        s=remove_direct_hook(s,h)
        removed.append(f"PirateAI.ShipCommandTweaks.{h}")
    survivors=[h for h in removed if f'Hook.Patch("{h}"' in s]
    if survivors:
        raise SystemExit("Hook.Patch registration survived removal: "+",".join(survivors))
    p.write_text(s,encoding="utf-8")
    after=hashlib.sha256(p.read_bytes()).hexdigest()
    rec={"file":"Lua/PirateAI/ShipCommandTweaks.lua","removed_registrations":removed,
         "before":before,"after":after,"test_only":True,"pass":before!=after}
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
