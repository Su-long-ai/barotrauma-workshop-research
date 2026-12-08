#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,gzip,json,pathlib,collections,re,xml.etree.ElementTree as ET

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

KEYLIKE=re.compile(r"^(?:label|roomname|entityname|entitydescription|missionname|missiondescription|talentdescription|afflictionname|afflictiondescription)[.][A-Za-z0-9_.:-]+$",re.I)
DYNAMIC=re.compile(r"^\[[A-Za-z_][A-Za-z0-9_.:-]*\]$")

def bool_attr(v):
    return str(v or "").strip().lower() in {"true","1","yes"}

def build_registration_map(root):
    out={}
    fl=root/"filelist.xml"
    try: x=ET.parse(fl).getroot()
    except Exception: return out
    for el in x.iter():
        p=(el.attrib.get("file") or "").replace("\\","/")
        if not p.lower().endswith(".sub"): continue
        p=re.sub(r"^%ModDir%/?","",p,flags=re.I)
        out[pathlib.PurePosixPath(p).as_posix()]=tag(el.tag)
    return out

def semantic_flags(text,cls,registered_as,owner):
    is_key=bool(KEYLIKE.fullmatch(text) or DYNAMIC.fullmatch(text))
    non_interactable=bool_attr(owner.attrib.get("NonInteractable")) if owner is not None else False
    hidden=bool_attr(owner.attrib.get("HiddenInGame")) if owner is not None else False
    if is_key:
        candidate=False
        reason="LOCALIZATION_OR_DYNAMIC_TOKEN"
    elif cls in {"SUB_SELECTION_NAME","SUB_SELECTION_DESCRIPTION"} and registered_as not in {"Submarine","PlayerSubmarine"}:
        candidate=False
        reason="NONPLAYER_ASSET_METADATA"
    elif cls=="RUNTIME_CIRCUITBOX_HEADER" and (non_interactable or hidden):
        candidate=False
        reason="NONINTERACTABLE_CIRCUITBOX"
    else:
        candidate=True
        reason="PLAYER_VISIBLE_CANDIDATE"
    return is_key,non_interactable,hidden,candidate,reason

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
            rel=str(p.relative_to(root)).replace("\\","/")
            registrations=build_registration_map(root)
            registered_as=registrations.get(rel,"")
            # Root metadata fields are scanned explicitly.
            for attr in ("name","description"):
                val=(x.attrib.get(attr) or "").strip()
                if val:
                    cls=classify(x,attr,parent)
                    is_key,nonint,hidden,candidate,reason=semantic_flags(val,cls,registered_as,None)
                    rows.append({
                        "WorkshopId":wid,"Title":title,"SubFile":rel,
                        "RegisteredAs":registered_as,"SubName":sub_name,"Class":cls,"Tag":tag(x.tag),"Attribute":attr,
                        "OwnerItemIdentifier":"","OwnerItemID":"","OwnerItemName":"","OwnerNonInteractable":"","OwnerHiddenInGame":"",
                        "IsLocalizationOrDynamicToken":str(is_key),"PlayerVisibleCandidate":str(candidate),"SemanticReason":reason,
                        "Text":val
                    })
            for el in x.iter():
                if el is x: continue
                for k,v in el.attrib.items():
                    if k.lower() not in VISIBLE: continue
                    v=(v or "").strip()
                    if not v: continue
                    owner=owner_item(el,parent)
                    cls=classify(el,k,parent)
                    is_key,nonint,hidden,candidate,reason=semantic_flags(v,cls,registered_as,owner)
                    rows.append({
                        "WorkshopId":wid,"Title":title,"SubFile":rel,
                        "RegisteredAs":registered_as,"SubName":sub_name,"Class":cls,"Tag":tag(el.tag),"Attribute":k,
                        "OwnerItemIdentifier":(owner.attrib.get("identifier","") if owner is not None else ""),
                        "OwnerItemID":(owner.attrib.get("ID","") if owner is not None else ""),
                        "OwnerItemName":(owner.attrib.get("name","") if owner is not None else ""),
                        "OwnerNonInteractable":(owner.attrib.get("NonInteractable","") if owner is not None else ""),
                        "OwnerHiddenInGame":(owner.attrib.get("HiddenInGame","") if owner is not None else ""),
                        "IsLocalizationOrDynamicToken":str(is_key),"PlayerVisibleCandidate":str(candidate),"SemanticReason":reason,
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
    fields=["WorkshopId","Title","SubFile","RegisteredAs","SubName","Class","Tag","Attribute","OwnerItemIdentifier","OwnerItemID","OwnerItemName","OwnerNonInteractable","OwnerHiddenInGame","IsLocalizationOrDynamicToken","PlayerVisibleCandidate","SemanticReason","Text"]
    with (out/"SUBTEXT_CONTEXTS.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(filtered)
    grouped=collections.defaultdict(lambda:collections.Counter())
    candidate_grouped=collections.defaultdict(lambda:collections.Counter())
    class_counts=collections.defaultdict(collections.Counter)
    semantic_counts=collections.defaultdict(collections.Counter)
    for r in filtered:
        grouped[r["WorkshopId"]][r["Text"]]+=1
        class_counts[r["WorkshopId"]][r["Class"]]+=1
        semantic_counts[r["WorkshopId"]][r["SemanticReason"]]+=1
        if r["PlayerVisibleCandidate"]=="True":
            candidate_grouped[r["WorkshopId"]][r["Text"]]+=1
    summary=[]
    for wid,title in TARGETS.items():
        c=grouped[wid]; pc=candidate_grouped[wid]
        summary.append({
            "WorkshopId":wid,"Title":title,
            "HitCount":sum(c.values()),"UniqueTextCount":len(c),
            "PlayerVisibleCandidateHitCount":sum(pc.values()),"PlayerVisibleCandidateUniqueCount":len(pc),
            "ClassCounts":dict(class_counts[wid]),"SemanticCounts":dict(semantic_counts[wid]),
            "TopTexts":[{"text":k,"count":v} for k,v in c.most_common(80)],
            "TopPlayerVisibleCandidates":[{"text":k,"count":v} for k,v in pc.most_common(80)],
        })
    (out/"SUBTEXT_CONTEXTS.json").write_text(json.dumps({
        "targets":summary,"errors":errors,"rows":filtered
    },ensure_ascii=False,indent=2),encoding="utf-8")
    md=["# Final SUB_TEXT_REVIEW context audit",""]
    for x in summary:
        md += [f"## {x['Title']} ({x['WorkshopId']})",
               f"- broad hits: **{x['HitCount']}**; unique: **{x['UniqueTextCount']}**",
               f"- player-visible candidates: **{x['PlayerVisibleCandidateHitCount']}**; unique: **{x['PlayerVisibleCandidateUniqueCount']}**",
               f"- classes: `{json.dumps(x['ClassCounts'],ensure_ascii=False)}`",
               f"- semantic reasons: `{json.dumps(x['SemanticCounts'],ensure_ascii=False)}`",""]
        for t in x["TopPlayerVisibleCandidates"][:20]:
            md.append(f"- {t['count']}× `{t['text'][:240].replace(chr(10),' ')}`")
        md.append("")
    if errors:
        md += ["## Errors",""]
        for e in errors: md.append("- "+json.dumps(e,ensure_ascii=False))
    (out/"SUMMARY.md").write_text("\n".join(md),encoding="utf-8")
    print(json.dumps({"rows":len(filtered),"errors":len(errors),"targets":len(TARGETS)},ensure_ascii=False))
if __name__=="__main__": main()
