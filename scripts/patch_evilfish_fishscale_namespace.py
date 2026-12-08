#!/usr/bin/env python3
import argparse,hashlib,json,pathlib,re

TOKEN=re.compile(r'(?i)(?<![A-Za-z0-9_])fishscale(?![A-Za-z0-9_])')
NEW="evilfish_fishscale"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    changes=[]
    total=0
    for p in sorted(a.root.rglob("*.xml")):
        raw=p.read_text(encoding="utf-8",errors="strict")
        n=len(TOKEN.findall(raw))
        if not n: continue
        before=sha(p)
        patched=TOKEN.sub(NEW,raw)
        p.write_text(patched,encoding="utf-8")
        changes.append({"file":str(p.relative_to(a.root)),"occurrences":n,"sha256_before":before,"sha256_after":sha(p)})
        total+=n
    remaining=[]
    new_hits=0
    for p in a.root.rglob("*.xml"):
        s=p.read_text(encoding="utf-8",errors="ignore")
        if TOKEN.search(s): remaining.append(str(p.relative_to(a.root)))
        new_hits += len(re.findall(r'(?i)(?<![A-Za-z0-9_])'+re.escape(NEW)+r'(?![A-Za-z0-9_])',s))
    if total<1: raise SystemExit("no fishscale tokens found")
    if remaining: raise SystemExit("old fishscale tokens remain: "+repr(remaining))
    if new_hits!=total: raise SystemExit(f"replacement count mismatch old={total} new={new_hits}")
    report={"source_workshop_id":"3637873201","old_identifier":"fishscale","new_identifier":NEW,
            "total_occurrences":total,"new_occurrences":new_hits,"changes":changes,"pass":True}
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
