#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys

TARGET = "docs/governance/PRODUCT_TARGET.json"
STAGES = ["SELECTED", "COMPOSED", "RUNTIME_PASS", "CLIENT_PASS", "READY"]
RANK = {s:i for i,s in enumerate(STAGES)}

def git(*args):
    p=subprocess.run(["git",*args],text=True,capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or "git failed")
    return p.stdout

def show(ref,path):
    p=subprocess.run(["git","show",f"{ref}:{path}"],text=True,capture_output=True)
    return p.stdout if p.returncode==0 else None

def workflows(ref):
    out=git("ls-tree","-r","--name-only",ref,".github/workflows")
    return {x.strip() for x in out.splitlines()
            if x.strip().endswith((".yml",".yaml"))}

def product_advanced(base_ref, head_ref):
    b=show(base_ref,TARGET)
    h=show(head_ref,TARGET)
    if h is None:
        return False
    head=json.loads(h)
    if b is None:
        return any(RANK.get(x.get("stage",""),-1) >= RANK["COMPOSED"]
                   for x in head.get("batches",[]))
    base=json.loads(b)
    old={x["id"]:x for x in base.get("batches",[]) if x.get("id")}
    for x in head.get("batches",[]):
        bid=x.get("id")
        if not bid:
            continue
        if RANK.get(x.get("stage",""),-1) > RANK.get(old.get(bid,{}).get("stage",""),-1):
            return True
    return False

def growth_errors(before, after, product_progress, bootstrap=False):
    added=after-before
    removed=before-after
    if not added:
        return []
    if bootstrap and product_progress and len(added)==1:
        return []
    if not product_progress:
        return ["maintenance/evidence PR may not add or replace workflow files"]
    if len(added)>1:
        return [f"product PR may replace at most one workflow, found {len(added)} additions"]
    if len(removed)<len(added):
        return ["product PR adding a workflow must retire at least one existing workflow"]
    return []

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--base-ref",required=True)
    ap.add_argument("--head-ref",default="HEAD")
    args=ap.parse_args()

    before=workflows(args.base_ref)
    after=workflows(args.head_ref)
    added=sorted(after-before)
    removed=sorted(before-after)
    progress=product_advanced(args.base_ref,args.head_ref)
    bootstrap=show(args.base_ref,TARGET) is None

    print(f"workflow count: {len(before)} -> {len(after)}; net={len(after)-len(before)}")
    if added: print("added:", *added, sep="\n  ")
    if removed: print("removed:", *removed, sep="\n  ")

    errors=growth_errors(before,after,progress,bootstrap)
    if errors:
        for e in errors:
            print("ERROR:",e)
        return 1
    if added and bootstrap:
        print("PASS: one-time product-progress gate bootstrap")
    elif added:
        print("PASS: one workflow replacement attached to a real product delta")
    else:
        print("PASS: workflow surface reused without new workflow files")
    return 0

if __name__=="__main__":
    sys.exit(main())
