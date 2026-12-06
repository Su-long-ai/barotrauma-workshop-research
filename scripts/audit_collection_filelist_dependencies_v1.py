import pathlib,sys,csv,json,re,datetime,xml.etree.ElementTree as ET,urllib.request,urllib.parse

APPID="602960"
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
manifest=base/"collection"/"COLLECTION_MANIFEST_FINAL_V1.csv"

with manifest.open(encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f))
ids=[r["WorkshopId"] for r in rows]
idset=set(ids)
titles={r["WorkshopId"]:r.get("FinalTitle","") for r in rows}

def tn(t):return t.split("}")[-1]
def parse_ids(s):
    return [x for x in re.split(r"[,;\s]+",s or "") if x.isdigit()]
def parse_apps(s):
    return [x for x in re.split(r"[,;\s]+",s or "") if x.isdigit()]

mods={};edges=[];apps=[];parse_fail=[]
for wid in ids:
    fl=root/wid/"filelist.xml"
    rec={"id":wid,"title":titles.get(wid,""),"downloaded":fl.exists(),"dependencies":[]}
    if not fl.exists():
        parse_fail.append({"id":wid,"reason":"filelist_missing"})
        mods[wid]=rec;continue
    try: rr=ET.parse(fl).getroot()
    except Exception as e:
        parse_fail.append({"id":wid,"reason":repr(e)});mods[wid]=rec;continue
    rec["package_name"]=rr.attrib.get("name","")
    rec["modversion"]=rr.attrib.get("modversion","")
    rec["gameversion"]=rr.attrib.get("gameversion","")
    for e in rr.iter():
        if tn(e.tag).lower()!="dependency":continue
        a=dict(e.attrib)
        depids=parse_ids(a.get("ids",""))
        appids=parse_apps(a.get("SteamAppIds","") or a.get("steamappids",""))
        optional=str(a.get("isoptional","False")).lower()=="true"
        order=a.get("order","None")
        d={"attrs":a,"ids":depids,"appids":appids,"optional":optional,"order":order}
        rec["dependencies"].append(d)
        for dep in depids:
            edges.append({
              "owner_id":wid,"owner_title":titles.get(wid,""),
              "dep_id":dep,"dep_in_collection":dep in idset,
              "optional":optional,"order":order,
              "declared_names":a.get("names",""),"identifier":a.get("identifier","")
            })
        for app in appids:
            apps.append({"owner_id":wid,"owner_title":titles.get(wid,""),"steam_app_id":app,"optional":optional,"identifier":a.get("identifier","")})
    mods[wid]=rec

external=sorted({e["dep_id"] for e in edges if not e["dep_in_collection"]})
external_meta={}
if external:
    for start in range(0,len(external),100):
        batch=external[start:start+100]
        form={"itemcount":len(batch)}
        for i,w in enumerate(batch):form[f"publishedfileids[{i}]"]=w
        req=urllib.request.Request("https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",
            data=urllib.parse.urlencode(form).encode(),headers={"User-Agent":"Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req,timeout=45) as resp:
                p=json.loads(resp.read().decode("utf-8","replace"))
            for d in p.get("response",{}).get("publishedfiledetails",[]):
                external_meta[str(d.get("publishedfileid"))]={
                  "result":d.get("result"),"title":d.get("title",""),"time_updated":d.get("time_updated"),
                  "lifetime_subscriptions":d.get("lifetime_subscriptions")
                }
        except Exception as e:
            external_meta["__error__"]=repr(e)

missing_required=[e for e in edges if not e["optional"] and not e["dep_in_collection"]]
missing_optional=[e for e in edges if e["optional"] and not e["dep_in_collection"]]
for e in missing_required+missing_optional:
    e["external_meta"]=external_meta.get(e["dep_id"],{})

out=base/"collection_dependency_audit";out.mkdir(parents=True,exist_ok=True)
summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "collection_count":len(ids),
 "downloaded_filelists":sum(m["downloaded"] for m in mods.values()),
 "parse_failures":parse_fail,
 "dependency_edges":len(edges),
 "required_edges":sum(not e["optional"] for e in edges),
 "optional_edges":sum(e["optional"] for e in edges),
 "missing_required_count":len(missing_required),
 "missing_required":missing_required,
 "missing_optional_count":len(missing_optional),
 "missing_optional":missing_optional,
 "steam_app_dependencies":apps,
 "external_metadata":external_meta,
 "pass_required_closure":not missing_required and not parse_fail,
}
(out/"COLLECTION_DEPENDENCY_AUDIT_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")

with (out/"DEPENDENCY_EDGES_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=["owner_id","owner_title","dep_id","dep_in_collection","optional","order","declared_names","identifier"]
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(edges)

print(json.dumps({
 "collection_count":summary["collection_count"],
 "downloaded_filelists":summary["downloaded_filelists"],
 "parse_failures":summary["parse_failures"],
 "dependency_edges":summary["dependency_edges"],
 "required_edges":summary["required_edges"],
 "optional_edges":summary["optional_edges"],
 "missing_required_count":summary["missing_required_count"],
 "missing_required":summary["missing_required"],
 "missing_optional_count":summary["missing_optional_count"],
 "steam_app_dependencies":summary["steam_app_dependencies"],
 "pass_required_closure":summary["pass_required_closure"],
},ensure_ascii=False,indent=2))
