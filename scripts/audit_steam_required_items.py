#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, sys, time, urllib.parse, urllib.request
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
DETAIL="https://steamcommunity.com/sharedfiles/filedetails/?id={}&l=english"
API="https://api.steampowered.com/IPublishedFileService/GetDetails/v1/"

class SteamRequiredParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]; self.required=set(); self.title=None; self._capture_title=False
    @staticmethod
    def _marker(attrs):
        return any(k in {"class","id"} and v and "requireditems" in re.sub(r"[^a-z]","",v.lower()) for k,v in attrs)
    def handle_starttag(self,tag,attrs):
        parent=self.stack[-1][0] if self.stack else False
        here=parent or self._marker(attrs); self.stack.append((here,tag))
        d=dict(attrs)
        if tag=="a" and here:
            m=re.search(r"(?:[?&]id=|/filedetails/\?id=)(\d{6,20})",d.get("href",""))
            if m:self.required.add(m.group(1))
        if tag in {"div","span"} and "workshopItemTitle" in str(d.get("class","")): self._capture_title=True
    def handle_endtag(self,tag):
        if self.stack:self.stack.pop()
        if tag in {"div","span"}:self._capture_title=False
    def handle_data(self,data):
        if self._capture_title and self.title is None:
            x=data.strip()
            if x:self.title=x

def api_details(ids:list[str], retries:int=4)->dict[str,dict]:
    """Official PublishedFile service. includechildren exposes Workshop dependency children."""
    out={}
    for off in range(0,len(ids),50):
        chunk=ids[off:off+50]
        q=[("includechildren","true"),("includetags","false"),("includevotes","false"),
           ("short_description","true"),("includemetadata","false")]
        q += [(f"publishedfileids[{i}]",wid) for i,wid in enumerate(chunk)]
        url=API+"?"+urllib.parse.urlencode(q)
        last=None
        for attempt in range(retries):
            try:
                req=urllib.request.Request(url,headers={"User-Agent":UA})
                with urllib.request.urlopen(req,timeout=30) as r:
                    data=json.loads(r.read().decode("utf-8"))
                rows=(data.get("response") or {}).get("publishedfiledetails") or []
                if not rows: raise RuntimeError("empty GetDetails response")
                for row in rows:
                    wid=str(row.get("publishedfileid",""))
                    if not wid: continue
                    children=[]
                    for c in row.get("children") or []:
                        cid=str(c.get("publishedfileid") if isinstance(c,dict) else c)
                        if cid and cid.isdigit(): children.append(cid)
                    out[wid]={
                        "id":wid,"title":row.get("title"),"result":row.get("result"),
                        "file_type":row.get("file_type"),
                        "required_items":sorted(set(children)),
                        "time_updated":row.get("time_updated"),
                        "source":"IPublishedFileService/GetDetails includechildren"
                    }
                break
            except Exception as e:
                last=e; time.sleep(1.5*(attempt+1))
        else:
            raise RuntimeError(f"GetDetails chunk failed: {last}")
    return out

def html_fetch(item_id:str,retries:int=3):
    last=None
    for attempt in range(retries):
        try:
            req=urllib.request.Request(DETAIL.format(item_id),headers={"User-Agent":UA,"Accept-Language":"en-US,en;q=0.9"})
            with urllib.request.urlopen(req,timeout=25) as r: raw=r.read()
            if len(raw)<15000:raise RuntimeError(f"placeholder/short Steam page ({len(raw)} bytes)")
            p=SteamRequiredParser();p.feed(raw.decode("utf-8","replace"))
            return {"id":item_id,"title":p.title,"required_items":sorted(p.required),"source":"community HTML RequiredItems"}
        except Exception as e:
            last=e;time.sleep(1.5*(attempt+1))
    raise RuntimeError(f"{item_id}: {last}")

def profile_roots(path:Path):
    root=ET.parse(path).getroot()
    return [e.attrib["id"] for e in root if e.tag.split("}")[-1]=="Workshop"]

def audit(profile:Path):
    explicit=profile_roots(profile)
    seen=set(); queue=list(explicit); details={}; errors=[]
    while queue:
        batch=[]
        while queue and len(batch)<50:
            wid=queue.pop(0)
            if wid not in seen: batch.append(wid)
        if not batch:continue
        try:
            recs=api_details(batch)
        except Exception as e:
            errors.append(str(e));recs={}
        for wid in batch:
            seen.add(wid)
            rec=recs.get(wid)
            if rec is None:
                try: rec=html_fetch(wid)
                except Exception as e:
                    errors.append(str(e));continue
            details[wid]=rec
            for dep in rec.get("required_items",[]):
                if dep not in seen and dep not in queue: queue.append(dep)
    closure=sorted(seen)
    missing=sorted(set(closure)-set(explicit))
    edges=sorted(
        ({"parent":parent,"child":child} for parent,rec in details.items() for child in rec.get("required_items",[])),
        key=lambda x:(x["parent"],x["child"])
    )
    return {
        "schema":"qyz.steam-required-items-audit.v2",
        "profile":str(profile),
        "explicit_workshop_ids":explicit,"explicit_workshop_count":len(explicit),
        "required_item_edges":edges,
        "recursive_workshop_closure":closure,"recursive_workshop_count":len(closure),
        "missing_required_items":missing,"missing_required_count":len(missing),
        "details":details,"network_errors":errors,
        "pass":not missing and not errors
    }

def main(argv=None):
    ap=argparse.ArgumentParser();ap.add_argument("--profile",type=Path,required=True)
    ap.add_argument("--out",type=Path);ap.add_argument("--allow-missing",action="store_true");a=ap.parse_args(argv)
    out=audit(a.profile);text=json.dumps(out,ensure_ascii=False,indent=2)+"\n"
    if a.out:a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(text,encoding="utf-8")
    print(text,end="")
    if out["network_errors"]:return 3
    if out["missing_required_items"] and not a.allow_missing:return 2
    return 0
if __name__=="__main__":sys.exit(main())
