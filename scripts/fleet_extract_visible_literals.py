#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,re
from pathlib import Path
from fleet_scan_subs import decode_sub_bytes,local,attrs_ci,CJK_RE,VISIBLE_TEXT_ATTRS,INTERNAL_TEXT_RE

def is_literal(v:str)->bool:
    s=" ".join(str(v or "").split()).strip()
    if not s or CJK_RE.search(s): return False
    if not re.search(r"[A-Za-z]",s): return False
    if INTERNAL_TEXT_RE.fullmatch(s) and ("." in s or "_" in s or "%" in s):
        return False
    return True

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--out",required=True)
    ap.add_argument("--sub-name",action="append",default=[])
    a=ap.parse_args()
    source=Path(a.source);wanted=set(a.sub_name)
    records=[]
    seen=set()
    for p in sorted(source.rglob("*.sub")):
        try:root,enc,_=decode_sub_bytes(p.read_bytes())
        except Exception:continue
        subname=attrs_ci(root).get("name","")
        if wanted and subname not in wanted:continue
        for e in root.iter():
            tag=local(e.tag)
            for key,value in attrs_ci(e).items():
                if key not in VISIBLE_TEXT_ATTRS:continue
                s=" ".join(value.split()).strip()
                if not is_literal(s):continue
                rec={"submarine":subname,"file":str(p.relative_to(source)).replace("\\","/"),
                     "encoding":enc,"tag":tag,"attribute":key,"value":s}
                sig=(rec["submarine"],tag,key,s)
                if sig in seen:continue
                seen.add(sig);records.append(rec)
    by_sub={}
    for r in records:by_sub[r["submarine"]]=by_sub.get(r["submarine"],0)+1
    out={"source":str(source),"submarines":sorted(wanted) if wanted else "ALL",
         "literal_count":len(records),"by_submarine":by_sub,"records":records}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    Path(a.out).write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"literal_count":len(records),"by_submarine":by_sub},ensure_ascii=False))

if __name__=="__main__":main()
