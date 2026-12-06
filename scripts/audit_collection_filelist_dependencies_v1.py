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
edge_seen=set();app_seen=set()

def find_filelists(itemdir):
    if not itemdir.exists(): return []
    root_file=itemdir/"filelist.xml"
    if root_file.exists():
        return [root_file]
    # Fallback only for unusual Workshop packages that do not expose a root filelist.
    # Do not parse every nested filelist when a root package exists: nested examples,
    # legacy copies or bundled subpackages are not necessarily enabled content packages.
    return sorted(p for p in itemdir.rglob("*") if p.is_file() and p.name.lower()=="filelist.xml")

for wid in ids:
    itemdir=root/wid
    filelists=find_filelists(itemdir)
    rec={"id":wid,"title":titles.get(wid,""),"downloaded":bool(filelists),"filelists":[],"dependencies":[]}
    if not filelists:
        parse_fail.append({"id":wid,"reason":"filelist_missing_recursive"})
        mods[wid]=rec;continue

    package_names=[];modversions=[];gameversions=[]
    parsed_any=False
    for fl in filelists:
        rel=str(fl.relative_to(itemdir)).replace("\\","/")
        try:
            rr=ET.parse(fl).getroot()
        except Exception as e:
            parse_fail.append({"id":wid,"file":rel,"reason":repr(e)})
            continue
        parsed_any=True
        pkg={
          "file":rel,
          "name":rr.attrib.get("name",""),
          "modversion":rr.attrib.get("modversion",""),
          "gameversion":rr.attrib.get("gameversion",""),
        }
        rec["filelists"].append(pkg)
        if pkg["name"]:package_names.append(pkg["name"])
        if pkg["modversion"]:modversions.append(pkg["modversion"])
        if pkg["gameversion"]:gameversions.append(pkg["gameversion"])

        for e in rr.iter():
            if tn(e.tag).lower()!="dependency":continue
            a=dict(e.attrib)
            depids=parse_ids(a.get("ids",""))
            appids=parse_apps(a.get("SteamAppIds","") or a.get("steamappids",""))
            optional=str(a.get("isoptional","False")).lower()=="true"
            order=a.get("order","None")
            d={"source_filelist":rel,"attrs":a,"ids":depids,"appids":appids,"optional":optional,"order":order}
            rec["dependencies"].append(d)
            for dep in depids:
                key=(wid,dep,optional,order,a.get("identifier",""),a.get("names",""))
                if key in edge_seen:continue
                edge_seen.add(key)
                edges.append({
                  "owner_id":wid,"owner_title":titles.get(wid,""),
                  "dep_id":dep,"dep_in_collection":dep in idset,
                  "optional":optional,"order":order,
                  "declared_names":a.get("names",""),"identifier":a.get("identifier",""),
                  "source_filelist":rel
                })
            for app in appids:
                key=(wid,app,optional,a.get("identifier",""))
                if key in app_seen:continue
                app_seen.add(key)
                apps.append({"owner_id":wid,"owner_title":titles.get(wid,""),"steam_app_id":app,"optional":optional,"identifier":a.get("identifier",""),"source_filelist":rel})

    if not parsed_any:
        rec["downloaded"]=False
    rec["package_name"]="; ".join(dict.fromkeys(package_names))
    rec["modversion"]="; ".join(dict.fromkeys(modversions))
    rec["gameversion"]="; ".join(dict.fromkeys(gameversions))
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
    fields=["owner_id","owner_title","dep_id","dep_in_collection","optional","order","declared_names","identifier","source_filelist"]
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
