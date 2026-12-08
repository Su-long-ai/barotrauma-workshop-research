#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,gzip,json,pathlib,collections,xml.etree.ElementTree as ET

VISIBLE={"text","displayname","description","custominteracttext","tooltip","header","title","label","message","prompt","statustext"}
TARGETS={
"2544952900":"ADV Beacon Stations",
"2552778989":"Astra's Wrecks",
"3166241648":"Beacon Variety [Beacon Reworks]",
"2389600483":"Beacons Extended",
"3845510546":"Contender",
"3138798239":"Facehurt's Beacon Stations",
"3114087512":"Immersive Repairs",
"2605405713":"SIN Beacon Stations",
"3050033928":"Ssparky's Reduxed Wreck Collection",
"2750789266":"高难狩猎",
"3218219821":"Artifacts and Ruins Enhanced",
"3245829510":"Even More Wrecks",
"3696204435":"More Content for Europa",
}

def tag(x): return x.split("}")[-1]
def read_sub(p):
    raw=p.read_bytes()
    if raw[:2]==b"\x1f\x8b": raw=gzip.decompress(raw)
    return ET.fromstring(raw.decode("utf-8","replace"))

def classify(el,attr,parent):
    t=tag(el.tag).lower(); a=attr.lower()
    if t=="itemlabel" and a=="text": return "RUNTIME_ITEMLABEL"
    if t=="label" and a=="header":
        cur=parent.get(el)
        while cur is not None:
            if tag(cur.tag).lower()=="circuitbox": return "RUNTIME_CIRCUITBOX_HEADER"
            cur=parent.get(cur)
        return "LABEL_HEADER"
    if t=="submarine" and a=="description": return "SUB_SELECTION_DESCRIPTION"
    if t=="submarine" and a in {"name","displayname"}: return "SUB_SELECTION_NAME"
    return "OTHER_VISIBLE_FIELD"

def owner_item(el,parent):
    cur=el
    while cur is not None:
        if tag(cur.tag).lower()=="item": return cur
        cur=parent.get(cur)
    return None

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--workshop-root",required=True)
    ap.add_argument("--output",required=True)
    args=ap.parse_args()
    wr=pathlib.Path(args.workshop_root); out=pathlib.Path(args.output); out.mkdir(parents=True,exist_ok=True)
    rows=[]; errors=[]
    for wid,title in TARGETS.items():
        root=wr/wid
        if not (root/"filelist.xml").exists():
            errors.append({"WorkshopId":wid,"Title":title,"Error":"DOWNLOAD_OR_FILELIST_MISSING"})
            continue
        for p in root.rglob("*.sub"):
            try: x=read_sub(p)
            except Exception as e:
                errors.append({"WorkshopId":wid,"Title":title,"File":str(p.relative_to(root)),"Error":repr(e)[:300]})
                continue
            parent={c:q for q in x.iter() for c in q}
            sub_name=(x.attrib.get("name") or "").strip()
            # Root metadata fields are scanned explicitly.
            for attr in ("name","description"):
                val=(x.attrib.get(attr) or "").strip()
                if val:
                    rows.append({
                        "WorkshopId":wid,"Title":title,"SubFile":str(p.relative_to(root)).replace("\\","/"),
                        "SubName":sub_name,"Class":classify(x,attr,parent),"Tag":tag(x.tag),"Attribute":attr,
                        "OwnerItemIdentifier":"","OwnerItemID":"","OwnerItemName":"","Text":val
                    })
            for el in x.iter():
                if el is x: continue
                for k,v in el.attrib.items():
                    if k.lower() not in VISIBLE: continue
                    v=(v or "").strip()
                    if not v: continue
                    owner=owner_item(el,parent)
                    rows.append({
                        "WorkshopId":wid,"Title":title,"SubFile":str(p.relative_to(root)).replace("\\","/"),
                        "SubName":sub_name,"Class":classify(el,k,parent),"Tag":tag(el.tag),"Attribute":k,
                        "OwnerItemIdentifier":(owner.attrib.get("identifier","") if owner is not None else ""),
                        "OwnerItemID":(owner.attrib.get("ID","") if owner is not None else ""),
                        "OwnerItemName":(owner.attrib.get("name","") if owner is not None else ""),
                        "Text":v
                    })
    # Keep only strings already judged English-like by the main scanner's broad rule.
    import re
    ascii_words=re.compile(r"[A-Za-z]{3,}")
    filtered=[]
    for r in rows:
        s=r["Text"]
        if ascii_words.search(s) and sum(ch.isalpha() for ch in s)>=4:
            filtered.append(r)
    fields=["WorkshopId","Title","SubFile","SubName","Class","Tag","Attribute","OwnerItemIdentifier","OwnerItemID","OwnerItemName","Text"]
    with (out/"SUBTEXT_CONTEXTS.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(filtered)
    grouped=collections.defaultdict(lambda:collections.Counter())
    class_counts=collections.defaultdict(collections.Counter)
    for r in filtered:
        grouped[r["WorkshopId"]][r["Text"]]+=1
        class_counts[r["WorkshopId"]][r["Class"]]+=1
    summary=[]
    for wid,title in TARGETS.items():
        c=grouped[wid]
        summary.append({
            "WorkshopId":wid,"Title":title,
            "HitCount":sum(c.values()),"UniqueTextCount":len(c),
            "ClassCounts":dict(class_counts[wid]),
            "TopTexts":[{"text":k,"count":v} for k,v in c.most_common(80)],
        })
    (out/"SUBTEXT_CONTEXTS.json").write_text(json.dumps({
        "targets":summary,"errors":errors,"rows":filtered
    },ensure_ascii=False,indent=2),encoding="utf-8")
    md=["# Final SUB_TEXT_REVIEW context audit",""]
    for x in summary:
        md += [f"## {x['Title']} ({x['WorkshopId']})",
               f"- hits: **{x['HitCount']}**; unique: **{x['UniqueTextCount']}**",
               f"- classes: `{json.dumps(x['ClassCounts'],ensure_ascii=False)}`",""]
        for t in x["TopTexts"][:20]:
            md.append(f"- {t['count']}× `{t['text'][:240].replace(chr(10),' ')}`")
        md.append("")
    if errors:
        md += ["## Errors",""]
        for e in errors: md.append("- "+json.dumps(e,ensure_ascii=False))
    (out/"SUMMARY.md").write_text("\n".join(md),encoding="utf-8")
    print(json.dumps({"rows":len(filtered),"errors":len(errors),"targets":len(TARGETS)},ensure_ascii=False))
if __name__=="__main__": main()
