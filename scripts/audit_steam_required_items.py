#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, sys, time, urllib.request
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
DETAIL="https://steamcommunity.com/sharedfiles/filedetails/?id={}&l=english"

class SteamRequiredParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]
        self.required=set()
        self.required_dlc=set()
        self.title=None
        self._capture_title=False
    @staticmethod
    def _marker(attrs):
        for k,v in attrs:
            if k in {"class","id"} and v and "requireditems" in re.sub(r"[^a-z]","",v.lower()):
                return True
        return False
    @staticmethod
    def _dlc_marker(attrs):
        for k,v in attrs:
            if k in {"class","id"} and v and "requireddlc" in re.sub(r"[^a-z]","",v.lower()):
                return True
        return False
    def handle_starttag(self,tag,attrs):
        parent_req=self.stack[-1][0] if self.stack else False
        parent_dlc=self.stack[-1][1] if self.stack else False
        here_req=parent_req or self._marker(attrs)
        here_dlc=parent_dlc or self._dlc_marker(attrs)
        self.stack.append((here_req,here_dlc,tag))
        d=dict(attrs)
        if tag=="a":
            href=d.get("href","")
            if here_req:
                m=re.search(r"(?:[?&]id=|/filedetails/\?id=)(\d{6,20})",href)
                if m:self.required.add(m.group(1))
            if here_dlc:
                m=re.search(r"store\.steampowered\.com/app/(\d+)",href)
                if m:self.required_dlc.add(m.group(1))
        if tag in {"div","span"}:
            c=str(d.get("class",""))
            if "workshopItemTitle" in c:self._capture_title=True
    def handle_endtag(self,tag):
        if self.stack:
            self.stack.pop()
        if tag in {"div","span"}:self._capture_title=False
    def handle_data(self,data):
        if self._capture_title and self.title is None:
            x=data.strip()
            if x:self.title=x

def fetch(item_id:str, retries:int=3):
    last=None
    for attempt in range(retries):
        try:
            req=urllib.request.Request(DETAIL.format(item_id),headers={"User-Agent":UA,"Accept-Language":"en-US,en;q=0.9"})
            with urllib.request.urlopen(req,timeout=25) as r:
                raw=r.read()
            text=raw.decode("utf-8","replace")
            if len(text)<15000:
                raise RuntimeError(f"placeholder/short Steam page ({len(text)} bytes)")
            p=SteamRequiredParser();p.feed(text)
            return {
                "id":item_id,"title":p.title,
                "required_items":sorted(p.required),
                "required_dlc":sorted(p.required_dlc),
                "html_bytes":len(raw)
            }
        except Exception as e:
            last=e
            time.sleep(1.5*(attempt+1))
    raise RuntimeError(f"{item_id}: {last}")

def profile_roots(path:Path):
    root=ET.parse(path).getroot()
    return [e.attrib["id"] for e in root if e.tag.split("}")[-1]=="Workshop"]

def audit(profile:Path):
    explicit=profile_roots(profile)
    seen=set();queue=list(explicit);details={};errors=[]
    while queue:
        wid=queue.pop(0)
        if wid in seen:continue
        seen.add(wid)
        try:
            rec=fetch(wid)
            details[wid]=rec
            for dep in rec["required_items"]:
                if dep not in seen and dep not in queue:queue.append(dep)
        except Exception as e:
            errors.append(str(e))
    closure=sorted(seen)
    missing=sorted(set(closure)-set(explicit))
    edges=[]
    for parent,rec in details.items():
        for child in rec["required_items"]:
            edges.append({"parent":parent,"child":child})
    return {
        "schema":"qyz.steam-required-items-audit.v1",
        "profile":str(profile),
        "explicit_workshop_ids":explicit,
        "explicit_workshop_count":len(explicit),
        "required_item_edges":sorted(edges,key=lambda x:(x["parent"],x["child"])),
        "recursive_workshop_closure":closure,
        "recursive_workshop_count":len(closure),
        "missing_required_items":missing,
        "missing_required_count":len(missing),
        "details":details,
        "network_errors":errors,
        "pass":not missing and not errors
    }

def main(argv=None):
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile",type=Path,required=True)
    ap.add_argument("--out",type=Path)
    ap.add_argument("--allow-missing",action="store_true")
    a=ap.parse_args(argv)
    out=audit(a.profile)
    text=json.dumps(out,ensure_ascii=False,indent=2)+"\n"
    if a.out:
        a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(text,encoding="utf-8")
    print(text,end="")
    if out["network_errors"]:return 3
    if out["missing_required_items"] and not a.allow_missing:return 2
    return 0
if __name__=="__main__":sys.exit(main())
