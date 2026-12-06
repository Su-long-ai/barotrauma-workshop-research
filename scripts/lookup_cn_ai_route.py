import urllib.request, urllib.parse, json, pathlib, datetime

COLLECTION_IDS=["3556322891","3841355397"]
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"/"research"
OUT.mkdir(parents=True,exist_ok=True)

def post(url, form):
    req=urllib.request.Request(url,data=urllib.parse.urlencode(form).encode(),headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req,timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8","replace"))

child_sources={}
for cid in COLLECTION_IDS:
    p=post("https://api.steampowered.com/ISteamRemoteStorage/GetCollectionDetails/v1/",
           {"collectioncount":1,"publishedfileids[0]":cid})
    ds=p.get("response",{}).get("collectiondetails",[])
    children=(ds[0].get("children",[]) if ds else [])
    for ch in children:
        wid=str(ch.get("publishedfileid") or "")
        if wid: child_sources.setdefault(wid,[]).append(cid)

ids=list(child_sources)
details=[]
for start in range(0,len(ids),100):
    batch=ids[start:start+100]
    form={"itemcount":len(batch)}
    for i,wid in enumerate(batch):form[f"publishedfileids[{i}]"]=wid
    p=post("https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",form)
    details.extend(p.get("response",{}).get("publishedfiledetails",[]))

matches=[]
for d in details:
    title=d.get("title","")
    desc=d.get("file_description","") or ""
    if "更像队友" in title or "更像队友" in desc or "AII" in title:
        ts=d.get("time_updated")
        matches.append({
          "WorkshopId":str(d.get("publishedfileid") or ""),
          "Title":title,
          "ShortDescription":d.get("short_description",""),
          "Description":desc,
          "Tags":[x.get("tag","") for x in d.get("tags",[]) if isinstance(x,dict)],
          "Subscriptions":d.get("subscriptions"),
          "LifetimeSubscriptions":d.get("lifetime_subscriptions"),
          "Favorites":d.get("favorited"),
          "UpdatedUTC":datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).isoformat() if ts else "",
          "FileSize":d.get("file_size"),
          "NumChildren":d.get("num_children"),
          "Sources":child_sources.get(str(d.get("publishedfileid") or ""),[]),
          "URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+str(d.get("publishedfileid") or "")
        })

result={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "collections":COLLECTION_IDS,
 "unique_children":len(ids),
 "details_returned":len(details),
 "matches":matches
}
(OUT/"AI_CN_LOOKUP.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
