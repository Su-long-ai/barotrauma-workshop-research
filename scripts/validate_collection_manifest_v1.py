import csv,json,pathlib,urllib.request,urllib.parse,time,datetime,collections

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"collection"/"COLLECTION_MANIFEST_V1.csv"
OUT=BASE/"collection"; OUT.mkdir(parents=True,exist_ok=True)

with SRC.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
ids=[r["WorkshopId"] for r in rows]
details=[]
for start in range(0,len(ids),100):
    batch=ids[start:start+100]
    form={"itemcount":len(batch)}
    for i,wid in enumerate(batch): form[f"publishedfileids[{i}]"]=wid
    req=urllib.request.Request(
      "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",
      data=urllib.parse.urlencode(form).encode(),
      headers={"User-Agent":"Mozilla/5.0"})
    last=None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req,timeout=45) as resp:
                payload=json.loads(resp.read().decode("utf-8","replace"))
            details.extend(payload.get("response",{}).get("publishedfiledetails",[]))
            last=None; break
        except Exception as e:
            last=repr(e); time.sleep(2*(attempt+1))
    if last: print("FAILED",start,last,flush=True)
    time.sleep(.4)

by={str(d.get("publishedfileid")):d for d in details}
audit=[]
for r in rows:
    d=by.get(r["WorkshopId"],{})
    def dt(v):
        try:return datetime.datetime.fromtimestamp(int(v),datetime.timezone.utc).isoformat()
        except:return ""
    audit.append({
      **r,
      "ApiResult":d.get("result",""),
      "LiveTitle":d.get("title",""),
      "LiveUpdatedUTC":dt(d.get("time_updated")),
      "LiveLifetimeSubscriptions":d.get("lifetime_subscriptions",""),
      "LiveCurrentSubscriptions":d.get("subscriptions",""),
      "LiveTags":"; ".join(x.get("tag","") for x in (d.get("tags") or []) if isinstance(x,dict)),
      "LiveBanned":d.get("banned",""),
      "LiveVisibility":d.get("visibility",""),
      "LiveFileSize":d.get("file_size",""),
      "LiveNumChildren":d.get("num_children",""),
    })

fields=list(audit[0].keys())
with (OUT/"COLLECTION_MANIFEST_VALIDATED_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(audit)

summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "requested":len(rows),"returned":len(details),
 "api_valid":sum(str(x["ApiResult"])=="1" for x in audit),
 "invalid_or_missing":[{"id":x["WorkshopId"],"title":x["Title"],"result":x["ApiResult"]} for x in audit if str(x["ApiResult"])!="1"],
 "title_mismatches":[{"id":x["WorkshopId"],"manifest":x["Title"],"live":x["LiveTitle"]} for x in audit if x["LiveTitle"] and x["Title"] and x["LiveTitle"]!=x["Title"]],
 "duplicate_ids":[k for k,v in collections.Counter(ids).items() if v>1],
}
(OUT/"COLLECTION_VALIDATION_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
