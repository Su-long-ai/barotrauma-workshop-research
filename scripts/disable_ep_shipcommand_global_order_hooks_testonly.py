#!/usr/bin/env python3
"""Test-only bisection: remove EP ShipCommandTweaks global Character order hooks 5/6.

The matched campaign test must distinguish "the callbacks do nothing" from
"registering these global Character hooks is itself unsafe on Barotrauma
1.15.34.1". Therefore this variant removes only the two Hook.Patch
registrations while retaining every other ShipCommandTweaks hook.
"""
import argparse, hashlib, json, pathlib, re

HOOKS = [
    ("PirateAI.ShipCommandTweaks.5", "AddCurrentOrder"),
    ("PirateAI.ShipCommandTweaks.6", "SetOrder"),
]

def remove_hook(source: str, hook_id: str, method: str):
    pattern = re.compile(
        r'\n    pcall\(function\(\)\n'
        r'        Hook\.Patch\("' + re.escape(hook_id) +
        r'", "Barotrauma\.Character", "' + re.escape(method) +
        r'", nil,\n'
        r'.*?'
        r'        end, Hook\.HookMethodType\.Before\)\n'
        r'    end\)\n',
        re.S,
    )
    out, n = pattern.subn(
        '\n    -- HOSTILE_TEST: removed ' + hook_id + '/' + method +
        ' registration for matched campaign bisection\n',
        source,
        count=1,
    )
    if n != 1:
        raise SystemExit(f"{hook_id}/{method}: expected exact one Hook.Patch block, removed {n}")
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    p=a.root/"Lua/PirateAI/ShipCommandTweaks.lua"
    before=hashlib.sha256(p.read_bytes()).hexdigest()
    s=p.read_text(encoding="utf-8")
    removed=[]
    for hook_id,method in HOOKS:
        s=remove_hook(s,hook_id,method)
        removed.append(f"{hook_id}/{method}")
    survivors=[
        hook_id for hook_id,_ in HOOKS
        if f'Hook.Patch("{hook_id}"' in s
    ]
    if survivors:
        raise SystemExit("global Character order Hook.Patch registration survived removal: "+",".join(survivors))
    p.write_text(s,encoding="utf-8")
    after=hashlib.sha256(p.read_bytes()).hexdigest()
    rec={
        "file":"Lua/PirateAI/ShipCommandTweaks.lua",
        "removed_registrations":removed,
        "before":before,
        "after":after,
        "test_only":True,
        "pass":before!=after,
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
