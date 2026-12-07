#!/usr/bin/env python3
"""Fetch Steam Workshop required-item/child metadata for top fleet candidates.

Uses the public ISteamRemoteStorage/GetPublishedFileDetails endpoint (no API key) so dependency
evidence is independent of whatever the mod author embedded in filelist.xml.
"""
from __future__ import annotations
import argparse,csv,html,json,re,time,urllib.parse,urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime,timezone
from pathlib import Path

EK_RE=re.compile(r"\bEK\b.*(Armory|Gunnery|Utilities|Dockyard)|EK\s+(Armory|Gunnery|Utilities|Dockyard)",re.I)
EA_RE=re.compile(r"Enhanced\s+Armaments",re.I)
TSM_RE=re.compile(r"T\.?S\.?M|问君此去几时还",re.I)

def read_csv(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def num(v):
    try:return float(v or 0)
    except:return 0.0

def fetch_details(ids,attempts=4):
    ids=list(dict.fromkeys(str(x) for x in ids if str(x)))
    out={}
    for start in range(0,len(ids),100):
        batch=ids[start:start+100]
        data={"itemcount":str(len(batch))}
        for i,wid in enumerate(batch):
            data[f"publishedfileids[{i}]"]=wid
        body=urllib.parse.urlencode(data).encode()
        last=None
        for attempt in range(1,attempts+1):
            try:
                req=urllib.request.Request(
                    "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",
                    data=body,
                    headers={"User-Agent":"qyz-barotrauma-fleet-audit/1.0"},
                    method="POST",
                )
                with urllib.request.urlopen(req,timeout=45) as resp:
                    payload=json.load(resp)
                for d in payload.get("response",{}).get("publishedfiledetails",[]):
                    out[str(d.get("publishedfileid",""))]=d
                last=None
                break
            except Exception as e:
                last=e
                time.sleep(attempt*2)
        if last is not None:
            raise RuntimeError(f"Steam details batch {start} failed: {last}")
    return out

def fetch_required_items_html(workshop_id, attempts=3):
    url=f"https://steamcommunity.com/sharedfiles/filedetails/?id={workshop_id}"
    last=None
    for attempt in range(1,attempts+1):
        try:
            req=urllib.request.Request(url,headers={
                "User-Agent":"Mozilla/5.0 qyz-barotrauma-fleet-audit/1.0",
                "Accept-Language":"en-US,en;q=0.8",
            })
            with urllib.request.urlopen(req,timeout=45) as resp:
                raw=resp.read().decode("utf-8","replace")
            low=raw.lower()
            # Steam localizes the visible "Required items" caption, but the container/class names
            # remain stable enough to use as the primary boundary.
            markers=("requireditemscontainer","required_items","required items")
            positions=[low.find(m) for m in markers if low.find(m)>=0]
            if not positions:
                return []
            pos=min(positions)
            end_candidates=[
                x for x in (
                    low.find("created by",pos),
                    low.find("workshopitemauthor",pos),
                    low.find("profile_small_header_name",pos),
                    low.find("workshopitemauthorname",pos),
                ) if x>pos
            ]
            end=min(end_candidates) if end_candidates else min(len(raw),pos+50000)
            block=raw[pos:end]
            found=[]
            seen=set()
            # Do not depend on a specific anchor nesting. Steam has changed the Required Items
            # markup multiple times; every actual dependency link still carries a filedetails id.
            ids=re.findall(r'(?:sharedfiles|workshop)/filedetails/\?[^"\'<>]*?id=(\d{8,12})',block,re.I)
            if not ids:
                ids=re.findall(r'filedetails/\?[^"\'<>]*?id=(\d{8,12})',block,re.I)
            for wid in ids:
                if wid==str(workshop_id) or wid in seen:
                    continue
                seen.add(wid)
                found.append({"publishedfileid":wid,"title":"","source":"steam_html_required_items"})
            return found
        except Exception as e:
            last=e
            time.sleep(attempt*2)
    if last is not None:
        print(f"HTML required-items fallback failed for {workshop_id}: {last}")
    return []


def env_from_titles(titles):
    has_ek=any(EK_RE.search(t or "") for t in titles)
    has_ea=any(EA_RE.search(t or "") for t in titles)
    if has_ek and has_ea:return "MILITARY_CONFLICT"
    if has_ek:return "EK_REMASTERED"
    if has_ea:return "NEUTRAL_EA"
    return "GENERIC"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--ranking",required=True)
    ap.add_argument("--out-dir",required=True)
    ap.add_argument("--top-per-role",type=int,default=20)
    args=ap.parse_args()
    out=Path(args.out_dir);out.mkdir(parents=True,exist_ok=True)
    rows=read_csv(args.ranking)
    wanted_roles={"BATTLESHIP","CARRIER","ATTACK","SUPPORT"}

    selected=[]
    seen=set()
    by_role=defaultdict(list)
    for r in rows:
        if r.get("FleetRoleV2") not in wanted_roles:continue
        if str(r.get("FinalBucket","")).startswith("HOLD_VERSION"):continue
        by_role[r["FleetRoleV2"]].append(r)
    for role,arr in by_role.items():
        arr.sort(key=lambda r:num(r.get("MainSelectionScore") or r.get("RoleScoreV2")),reverse=True)
        mains=[r for r in arr if str(r.get("FinalBucket","")).startswith("MAIN")]
        pool=mains+arr
        count=0
        for r in pool:
            wid=r.get("WorkshopId","")
            if not wid or wid in seen:continue
            selected.append(r);seen.add(wid);count+=1
            if count>=args.top_per_role:break

    parent_details=fetch_details([r["WorkshopId"] for r in selected])
    required_by_parent={}
    child_ids=[]
    html_needed=[]
    for r in selected:
        wid=r["WorkshopId"]
        d=parent_details.get(wid,{})
        children=[]
        for ch in d.get("children") or []:
            cid=str(ch.get("publishedfileid",""))
            if cid:
                children.append({"publishedfileid":cid,"title":"","source":"steam_api_children"})
        required_by_parent[wid]=children
        if not children:
            html_needed.append(wid)

    # Public Workshop pages are the slow fallback for Required Items. Fetch them concurrently
    # with a bounded pool so a 100-root frontier cannot consume the workflow timeout serially.
    if html_needed:
        with ThreadPoolExecutor(max_workers=min(12,len(html_needed))) as ex:
            futs={ex.submit(fetch_required_items_html,wid):wid for wid in html_needed}
            for fut in as_completed(futs):
                wid=futs[fut]
                try:
                    required_by_parent[wid]=fut.result()
                except Exception as e:
                    print(f"HTML required-items worker failed for {wid}: {e}")
                    required_by_parent[wid]=[]

    for r in selected:
        wid=r["WorkshopId"]
        for ch in required_by_parent.get(wid,[]):
            cid=str(ch.get("publishedfileid",""))
            if cid:child_ids.append(cid)
    child_details=fetch_details(child_ids)

    edges=[]
    flags=[]
    raw={"parents":parent_details,"children":child_details}
    for r in selected:
        wid=r["WorkshopId"]
        d=parent_details.get(wid,{})
        children=required_by_parent.get(wid,[])
        child_titles=[]
        child_wids=[]
        child_sources=[]
        for ch in children:
            cid=str(ch.get("publishedfileid",""))
            if not cid:continue
            cd=child_details.get(cid,{})
            title=cd.get("title","") or ch.get("title","")
            child_wids.append(cid);child_titles.append(title);child_sources.append(ch.get("source",""))

            edges.append({
                "ParentWorkshopId":wid,
                "ParentSteamTitle":d.get("title",""),
                "ParentSubmarine":r.get("SubName",""),
                "FleetRole":r.get("FleetRoleV2",""),
                "FinalBucket":r.get("FinalBucket",""),
                "ChildWorkshopId":cid,
                "ChildTitle":title,
                "ChildResult":cd.get("result",""),
                "ChildTimeUpdatedUTC":datetime.fromtimestamp(int(cd.get("time_updated") or 0),tz=timezone.utc).isoformat() if cd.get("time_updated") else "",
                "DependencySource":ch.get("source",""),
            })
        env=env_from_titles(child_titles)
        flags.append({
            "WorkshopId":wid,
            "SteamTitle":d.get("title",""),
            "SteamResult":d.get("result",""),
            "SteamTimeUpdatedUTC":datetime.fromtimestamp(int(d.get("time_updated") or 0),tz=timezone.utc).isoformat() if d.get("time_updated") else "",
            "NumChildrenReported":d.get("num_children",len(children)),
            "ResolvedChildCount":len(child_wids),
            "RequiredWorkshopIds":";".join(child_wids),
            "RequiredTitles":";".join(child_titles),
            "DependencySources":";".join(dict.fromkeys(x for x in child_sources if x)),
            "DetectedMilitaryEnvironment":env,
            "HasTSMChild":"YES" if any(TSM_RE.search(x or "") for x in child_titles) else "NO",
            "FleetRole":r.get("FleetRoleV2",""),
            "StaticBucketBeforeSteam":r.get("FinalBucket",""),
        })

    def write(name,data,fields):
        with (out/name).open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(data)
    flag_fields=["WorkshopId","SteamTitle","SteamResult","SteamTimeUpdatedUTC","NumChildrenReported","ResolvedChildCount",
                 "RequiredWorkshopIds","RequiredTitles","DependencySources","DetectedMilitaryEnvironment","HasTSMChild","FleetRole","StaticBucketBeforeSteam"]
    edge_fields=["ParentWorkshopId","ParentSteamTitle","ParentSubmarine","FleetRole","FinalBucket","ChildWorkshopId",
                 "ChildTitle","ChildResult","ChildTimeUpdatedUTC","DependencySource"]
    write("STEAM_DEPENDENCY_FLAGS_V1.csv",flags,flag_fields)
    write("STEAM_REQUIRED_ITEM_EDGES_V1.csv",edges,edge_fields)
    (out/"STEAM_DETAILS_RAW_V1.json").write_text(json.dumps(raw,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

    summary={
        "selected_workshop_roots":len(selected),
        "parent_details_resolved":sum(1 for r in selected if r["WorkshopId"] in parent_details),
        "required_item_edges":len(edges),
        "parents_with_children":sum(1 for x in flags if int(x["ResolvedChildCount"] or 0)>0),
        "ek_route":sum(1 for x in flags if x["DetectedMilitaryEnvironment"]=="EK_REMASTERED"),
        "ea_route":sum(1 for x in flags if x["DetectedMilitaryEnvironment"]=="NEUTRAL_EA"),
        "military_conflicts":sum(1 for x in flags if x["DetectedMilitaryEnvironment"]=="MILITARY_CONFLICT"),
    }
    (out/"STEAM_DEPENDENCY_STATUS_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))

if __name__=="__main__":main()
