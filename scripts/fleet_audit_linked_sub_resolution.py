#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,re
from pathlib import Path
from fleet_scan_subs import decode_sub_bytes,local,attrs_ci,LINKED_PAYLOAD_RE

def find_target(source:Path,name:str):
    hits=[]
    for p in source.rglob("*.sub"):
        try:r,_,_=decode_sub_bytes(p.read_bytes())
        except Exception:continue
        if attrs_ci(r).get("name","")==name:hits.append((p,r))
    if len(hits)!=1:
        raise SystemExit(f"expected one target {name!r}, got {[str(x[0]) for x in hits]}")
    return hits[0]

def resolve_ref(source:Path,ref:str):
    norm=ref.replace("\\","/").strip()
    candidates=[]
    if norm.lower().startswith("%moddir%/"):
        candidates.append(source/norm[len("%ModDir%/"):])
    elif norm.lower().startswith("localmods/"):
        rest=norm[len("LocalMods/"):]
        parts=rest.split("/",1)
        if len(parts)==2:
            candidates.append(source/rest)
            candidates.append(source/parts[1])
        else:candidates.append(source/rest)
    else:
        candidates.append(source/norm)
    for p in candidates:
        if p.exists():return p,[]
    base=Path(norm).name.lower()
    matches=[p for p in source.rglob("*.sub") if p.name.lower()==base]
    if len(matches)==1:return matches[0],[]
    return None,[str(x.relative_to(source)).replace("\\","/") for x in matches]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--sub-name",required=True)
    ap.add_argument("--workshop-id",required=True)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    source=Path(a.source);target,root=find_target(source,a.sub_name)
    refs=[]
    for e in root.iter():
        if local(e.tag)!="linkedsubmarine":continue
        ea=attrs_ci(e)
        ref=ea.get("filepath") or ea.get("file") or ea.get("shuttlename") or ea.get("name") or ""
        if ref:refs.append(ref)
    rows=[]
    for ref in refs:
        payload=bool(LINKED_PAYLOAD_RE.search(ref))
        resolved,ambiguous=resolve_ref(source,ref)
        rec={"ref":ref,"payload_like":payload,"resolved":bool(resolved),"ambiguous_matches":ambiguous}
        if resolved:
            rec["resolved_file"]=str(resolved.relative_to(source)).replace("\\","/")
            try:
                rr,_,_=decode_sub_bytes(resolved.read_bytes())
                aa=attrs_ci(rr)
                rec["resolved_sub_name"]=aa.get("name","")
                rec["resolved_type"]=aa.get("type","")
                rec["resolved_class"]=aa.get("class","") or aa.get("submarineclass","")
            except Exception as e:rec["decode_error"]=repr(e)
        rows.append(rec)
    craft=[x for x in rows if not x["payload_like"]]
    resolved_craft=[x for x in craft if x["resolved"]]
    out={
        "workshop_id":a.workshop_id,
        "submarine":a.sub_name,
        "target_file":str(target.relative_to(source)).replace("\\","/"),
        "declared_linked_count":len(rows),
        "declared_craft_count":len(craft),
        "resolved_craft_count":len(resolved_craft),
        "unresolved_craft_count":sum(not x["resolved"] for x in craft),
        "links":rows,
    }
    out["carrier_link_integrity_pass"]=len(resolved_craft)>=3 and out["unresolved_craft_count"]==0
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    Path(a.out).write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
