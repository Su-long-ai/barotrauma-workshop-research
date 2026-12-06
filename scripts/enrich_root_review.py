import csv, json, pathlib, urllib.request, urllib.parse, time, re, datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"triage"/"ROOT_REVIEW_QUEUE.csv"
OUT=BASE/"enriched"
OUT.mkdir(parents=True,exist_ok=True)

with SRC.open(encoding="utf-8-sig",newline="") as f:
    queue=list(csv.DictReader(f))
ids=[r["WorkshopId"] for r in queue]
details=[]

for start in range(0,len(ids),100):
    batch=ids[start:start+100]
    form={"itemcount":len(batch)}
    for i,wid in enumerate(batch): form[f"publishedfileids[{i}]"]=wid
    body=urllib.parse.urlencode(form).encode()
    err=None
    for attempt in range(4):
        try:
            req=urllib.request.Request(
                "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",
                data=body,headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req,timeout=50) as resp:
                payload=json.loads(resp.read().decode("utf-8","replace"))
            got=payload.get("response",{}).get("publishedfiledetails",[])
            details.extend(got)
            print("BATCH",start//100+1,"requested",len(batch),"returned",len(got),flush=True)
            err=None;break
        except Exception as e:
            err=repr(e);print("RETRY",attempt+1,err,flush=True);time.sleep(2*(attempt+1))
    if err: print("FAILED_BATCH",start//100+1,err,flush=True)
    time.sleep(.25)

byid={str(d.get("publishedfileid")):d for d in details}
(OUT/"root_review_details.json").write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding="utf-8")

def unixdt(v):
    try:return datetime.datetime.fromtimestamp(int(v),datetime.timezone.utc).isoformat()
    except:return ""
def clean(s):
    s=re.sub(r"\[/?(?:b|i|u|h\d|url(?:=[^\]]+)?)\]"," ",s or "",flags=re.I)
    s=re.sub(r"\s+"," ",s)
    return s.strip()
def extract_workshop_ids(s):
    vals=re.findall(r"(?:id=|sharedfiles/filedetails/\?id=)(\d{7,12})",s or "",flags=re.I)
    return ";".join(dict.fromkeys(vals))

rows=[]
for q in queue:
    d=byid.get(q["WorkshopId"],{})
    desc=d.get("file_description","") or ""
    tags="; ".join(x.get("tag","") for x in d.get("tags",[]) if isinstance(x,dict))
    rows.append({
        **q,
        "ApiResult":d.get("result",""),
        "FullDescription":clean(desc),
        "DescriptionWorkshopLinks":extract_workshop_ids(desc),
        "ApiTags":tags,
        "ApiTimeCreatedUTC":unixdt(d.get("time_created")),
        "ApiTimeUpdatedUTC":unixdt(d.get("time_updated")),
        "ApiLifetimeSubscriptions":d.get("lifetime_subscriptions",""),
        "ApiCurrentSubscriptions":d.get("subscriptions",""),
        "ApiFavorites":d.get("favorited",""),
        "ApiViews":d.get("views",""),
        "ApiNumChildren":d.get("num_children",""),
        "ApiFileSize":d.get("file_size",""),
        "ApiBanned":d.get("banned",""),
        "ApiVisibility":d.get("visibility",""),
    })

fields=list(rows[0].keys())
with (OUT/"ROOT_REVIEW_ENRICHED.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

summary={
    "requested":len(ids),"returned":len(details),
    "api_ok":sum(str(r["ApiResult"])=="1" for r in rows),
    "with_description_links":sum(bool(r["DescriptionWorkshopLinks"]) for r in rows),
    "with_chinese_description":sum(bool(re.search(r"[\u3400-\u9fff]",r["FullDescription"])) for r in rows),
    "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
}
(OUT/"ENRICHMENT_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
