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
        new_rank=RANK.get(x.get("stage",""),-1)
        old_rank=RANK.get(old.get(bid,{}).get("stage",""),-1)
        if new_rank > old_rank:
            return True
    return False

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--base-ref",required=True)
    ap.add_argument("--head-ref",default="HEAD")
    args=ap.parse_args()

    before=workflows(args.base_ref)
    after=workflows(args.head_ref)
    added=sorted(after-before)
    removed=sorted(before-after)
    net=len(after)-len(before)

    print(f"workflow count: {len(before)} -> {len(after)}; net={net}")
    if added: print("added:", *added, sep="\n  ")
    if removed: print("removed:", *removed, sep="\n  ")

    if net <= 0:
        print("PASS: workflow surface did not grow")
        return 0

    # Bootstrap exception: this PR installs the product-progress gate itself.
    # After the canonical target exists in the base branch, net workflow growth is zero.
    base_target = show(args.base_ref, TARGET)
    if base_target is None and product_advanced(args.base_ref, args.head_ref) and net == 1:
        print("PASS: one-time product-progress gate bootstrap")
        return 0

    print("ERROR: workflow surface may not grow after bootstrap; reuse or retire an existing driver")
    return 1

if __name__=="__main__":
    sys.exit(main())
