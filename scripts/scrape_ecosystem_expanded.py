import urllib.request,urllib.parse,re,json,pathlib,time,concurrent.futures,csv,datetime,collections
OUT=pathlib.Path(__file__).resolve().parents[1] / "data" / "latest"; OUT.mkdir(parents=True,exist_ok=True)
TAGS=["Submarine","Item","Item assembly","Weapons","Equipment","Monster","Mission","Outpost","Beacon station","Wreck","Environment","Art","Language","QOL","Medical","Gameplay mechanics","Total conversion","Event set","Server-side","Client-side","Game mode","Library","Ruin","Outdated","Multiplayer","Chinese","Lua","LuaCs","Campaign","Character"]
SORTS=["trend","mostrecent","toprated"]
KEYWORDS=["AI","bot","automation","crew","singleplayer","reactor","sonar","medical","surgery","monster","weapon","mission","campaign","faction","cosmetic","sound","performance","LuaCs","translation","Chinese","汉化","中文","submarine","outpost","wreck","map","graphics","texture","animation","total conversion","roleplay"]
HEAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}
def parse_page(kind,value,sort,page):
    q={"appid":"602960","browsesort":sort,"actualsort":sort,"section":"collections" if kind=="collection" else "readytouseitems","p":str(page),"numperpage":"30","l":"english"}
    if kind=="tag" and value:q["requiredtags[]"]=value
    if kind=="keyword" and value:q["searchtext"]=value
    u="https://steamcommunity.com/workshop/browse/?"+urllib.parse.urlencode(q)
    err=""
    for attempt in range(3):
        try:
            req=urllib.request.Request(u,headers=HEAD)
            with urllib.request.urlopen(req,timeout=35) as resp:t=resp.read().decode("utf-8","replace")
            total=re.search(r'total_count\\":(\d+)',t)
            m=re.search(r'results\\":\[(.*?)\],\\\"next_cursor',t,re.S)
            arr=[]
            if m:
                decoded=json.loads('"'+m.group(1)+'"')
                arr=json.loads("["+decoded+"]")
            sq=re.search(r'serverQuery\\":\{(.*?)\},\\\"workshopNumbers',t,re.S)
            actual=re.search(r'browse_sort\\":\\\"([^\\\"]+)',sq.group(1)) if sq else None
            totalall=re.search(r'workshopNumbers\\":\{\\\"total\\\":(\\d+)',t)
            for x in arr:
                x["_discovery_kind"]=kind;x["_discovery_value"]=value;x["_requested_sort"]=sort;x["_page"]=page
            return {"kind":kind,"value":value,"sort":sort,"page":page,"url":u,"total":int(total.group(1)) if total else None,
                    "actual_sort":actual.group(1) if actual else "","workshop_total":int(totalall.group(1)) if totalall else None,
                    "items":arr,"bytes":len(t),"error":""}
        except Exception as e:
            err=repr(e);time.sleep(1+attempt)
    return {"kind":kind,"value":value,"sort":sort,"page":page,"url":u,"total":None,"actual_sort":"","workshop_total":None,"items":[],"bytes":0,"error":err}
jobs=[("tag",tag,sort,page) for tag in TAGS for sort in SORTS for page in range(1,6)]
jobs += [("keyword",kw,sort,page) for kw in KEYWORDS for sort in ["trend","mostrecent"] for page in range(1,4)]
jobs += [("collection","",sort,page) for sort in SORTS for page in range(1,6)]
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    futs=[ex.submit(parse_page,*j) for j in jobs]
    for i,f in enumerate(concurrent.futures.as_completed(futs),1):
        x=f.result();results.append(x)
        if i%30==0:print("PROGRESS",i,"/",len(jobs),flush=True)
results.sort(key=lambda x:(x["kind"],x["value"],SORTS.index(x["sort"]),x["page"]))
(OUT/"BROWSE_SNAPSHOT_EXPANDED.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
byid={}
for page in results:
    for x in page["items"]:
        wid=x.get("publishedfileid")
        if not wid:continue
        if wid not in byid:byid[wid]=dict(x);byid[wid]["DiscoverySources"]=[]
        src=f'{page["kind"]}:{page["value"] or "all"}:{page["sort"]}:p{page["page"]}'
        if src not in byid[wid]["DiscoverySources"]:byid[wid]["DiscoverySources"].append(src)
fields=["WorkshopId","Title","ShortDescription","Tags","Subscriptions","LifetimeSubscriptions","Favorites","LifetimeFavorites","Views","Comments","TimeCreatedUTC","TimeUpdatedUTC","FileSize","NumChildren","DiscoverySources","PreviewURL","URL"]
rows=[]
for wid,x in byid.items():
    def dt(v):
        try:return datetime.datetime.fromtimestamp(int(v),datetime.timezone.utc).isoformat()
        except:return ""
    rows.append({"WorkshopId":wid,"Title":x.get("title",""),"ShortDescription":x.get("short_description",""),
        "Tags":"; ".join(t.get("tag","") for t in x.get("tags",[]) if isinstance(t,dict)),
        "Subscriptions":x.get("subscriptions",""),"LifetimeSubscriptions":x.get("lifetime_subscriptions",""),
        "Favorites":x.get("favorited",""),"LifetimeFavorites":x.get("lifetime_favorited",""),
        "Views":x.get("views",""),"Comments":x.get("num_comments_public",""),
        "TimeCreatedUTC":dt(x.get("time_created")),"TimeUpdatedUTC":dt(x.get("time_updated")),
        "FileSize":x.get("file_size",""),"NumChildren":x.get("num_children",""),
        "DiscoverySources":"; ".join(x["DiscoverySources"]),"PreviewURL":x.get("preview_url",""),
        "URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+wid})
rows.sort(key=lambda r:r["WorkshopId"])
with (OUT/"BROWSE_SAMPLE_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
with (OUT/"QUERY_SUMMARY_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["kind","value","sort","page","total","actual_sort","sample_count","workshop_total","error"]);w.writeheader()
    for x in results:w.writerow({"kind":x["kind"],"value":x["value"],"sort":x["sort"],"page":x["page"],"total":x["total"],"actual_sort":x["actual_sort"],"sample_count":len(x["items"]),"workshop_total":x["workshop_total"],"error":x["error"]})
print("DONE queries",len(results),"failed",sum(bool(x["error"]) for x in results),"unique_items_and_collections",len(rows))
print("BY_KIND",collections.Counter(x["kind"] for x in results))
for tag in TAGS:
 xs=[x for x in results if x["kind"]=="tag" and x["value"]==tag and x["sort"]=="trend" and x["page"]==1]
 vals=[x["total"] for x in xs if x["total"] is not None]
 print("TAG",tag,vals[0] if vals else "N/A")
for x in results:
 if x["kind"]=="collection" and x["page"]==1:print("COLLECTIONS",x["sort"],"count",x["total"])
for kw in KEYWORDS:
 xs=[x for x in results if x["kind"]=="keyword" and x["value"]==kw and x["sort"]=="trend" and x["page"]==1]
 vals=[x["total"] for x in xs if x["total"] is not None]
 print("KW",kw,vals[0] if vals else "N/A")

