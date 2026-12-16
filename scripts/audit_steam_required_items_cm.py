#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
from xml.etree import ElementTree as ET

def roots(profile:Path):
    return [e.attrib["id"] for e in ET.parse(profile).getroot() if e.tag.split("}")[-1]=="Workshop"]

def steam_details(ids):
    try:
        import steam.monkey
        steam.monkey.patch_all()
    except Exception:
        pass
    from steam.client import SteamClient
    from steam.enums import EResult
    from steam.utils.proto import proto_to_dict
    c=SteamClient()
    result=c.anonymous_login()
    if result != EResult.OK:
        raise RuntimeError(f"anonymous_login={result}")
    try:
        resp=c.send_um_and_wait("PublishedFile.GetDetails#1",{
            "publishedfileids":[int(x) for x in ids],
            "includetags":False,
            "includeadditionalpreviews":False,
            "includechildren":True,
            "includekvtags":False,
            "includevotes":False,
            "short_description":True,
            "includeforsaledata":False,
            "includemetadata":False,
            "language":0,
        },timeout=30,raises=True)
        if resp is None: raise RuntimeError("no PublishedFile response")
        if resp.header.eresult != EResult.OK:
            raise RuntimeError(f"PublishedFile.GetDetails={resp.header.eresult}: {resp.header.error_message}")
        data=proto_to_dict(resp.body)
        rows=data.get("publishedfiledetails") or []
        out={}
        for row in rows:
            wid=str(row.get("publishedfileid") or "")
            if not wid:continue
            children=[]
            for child in row.get("children") or []:
                if isinstance(child,dict):
                    cid=child.get("publishedfileid") or child.get("child_publishedfileid")
                else:cid=child
                if cid is not None and str(cid).isdigit():children.append(str(cid))
            out[wid]={
                "id":wid,"title":row.get("title"),"result":row.get("result"),
                "file_type":row.get("file_type"),"time_updated":row.get("time_updated"),
                "required_items":sorted(set(children)),
            }
        return out
    finally:
        c.logout()

def audit(profile:Path, subscription_only=None):
    active=roots(profile)
    subscription_only=list(dict.fromkeys(str(x) for x in (subscription_only or []) if str(x)))
    explicit=list(dict.fromkeys(active+subscription_only))
    seen=set();queue=list(explicit);details={};errors=[]
    while queue:
        batch=[]
        while queue and len(batch)<50:
            x=queue.pop(0)
            if x not in seen:batch.append(x)
        if not batch:continue
        try:recs=steam_details(batch)
        except Exception as e:
            errors.append(repr(e));break
        for wid in batch:
            seen.add(wid)
            rec=recs.get(wid)
            if rec is None:
                errors.append(f"missing details for {wid}");continue
            details[wid]=rec
            for dep in rec["required_items"]:
                if dep not in seen and dep not in queue:queue.append(dep)
    closure=sorted(seen)
    missing=sorted(set(closure)-set(explicit))
    edges=sorted([{"parent":p,"child":c} for p,r in details.items() for c in r["required_items"]],key=lambda x:(x["parent"],x["child"]))
    return {
      "schema":"qyz.steam-required-items-cm-audit.v1",
      "transport":"anonymous Steam CM PublishedFile.GetDetails#1 includechildren=true",
      "profile":str(profile).replace("\\","/"),
      "active_workshop_ids":active,"active_workshop_count":len(active),
      "subscription_only_ids":subscription_only,"subscription_only_count":len(subscription_only),
      "explicit_workshop_ids":explicit,"explicit_workshop_count":len(explicit),
      "required_item_edges":edges,"recursive_workshop_closure":closure,"recursive_workshop_count":len(closure),
      "missing_required_items":missing,"missing_required_count":len(missing),"details":details,"errors":errors,
      "pass":not errors and not missing
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--release-plan",type=Path)
    ap.add_argument("--allow-missing",action="store_true")
    a=ap.parse_args()
    subscription_only=[]
    if a.release_plan:
        plan=json.loads(a.release_plan.read_text(encoding="utf-8-sig"))
        subscription_only=(plan.get("release_gates",{}).get("subscription_dependency_closure",{}).get("subscription_only_ids") or [])
    r=audit(a.profile,subscription_only)
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps(r,ensure_ascii=True,indent=2))
    if r["errors"]:return 3
    if r["missing_required_items"] and not a.allow_missing:return 2
    return 0
if __name__=="__main__":sys.exit(main())
