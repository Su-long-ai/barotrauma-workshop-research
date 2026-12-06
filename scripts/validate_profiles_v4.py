import pathlib,sys,json,datetime,xml.etree.ElementTree as ET,re

APPID="602960"
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
support=base/"local_support"

collection_ids=set()
collection_manifest=base/"collection"/"COLLECTION_MANIFEST_FINAL_V1.csv"
if collection_manifest.exists():
    import csv
    with collection_manifest.open(encoding="utf-8-sig",newline="") as f:
        collection_ids={r["WorkshopId"] for r in csv.DictReader(f)}

profile_paths=[base/"decisions"/"QYZ_LATEST_CN_RICH_CAMPAIGN_V4.xml"]
profile_paths += sorted((base/"profiles").glob("*_V4.xml"))

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except Exception:return None
def pkg_meta(p):
    tr=parse(p)
    if not tr:return None
    r=tr.getroot()
    return {
      "name":r.attrib.get("name",""),"modversion":r.attrib.get("modversion",""),"gameversion":r.attrib.get("gameversion",""),
      "dependencies":[dict(x.attrib) for x in r.iter() if tn(x.tag).lower()=="dependency"]
    }

# Local package name -> metadata/path.
locals={}
for fl in support.glob("*/filelist.xml"):
    m=pkg_meta(fl)
    if m: locals[m["name"]]={"meta":m,"path":str(fl.parent.relative_to(base))}

# Workshop id -> metadata.
workshop={}
for md in steamroot.iterdir() if steamroot.exists() else []:
    if not md.is_dir():continue
    m=pkg_meta(md/"filelist.xml")
    if m:workshop[md.name]=m

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"profiles":{}}
overall=True
for p in profile_paths:
    rec={"path":str(p.relative_to(base)),"errors":[],"warnings":[],"dependency_checks":[],"entries":[]}
    tr=parse(p)
    if not tr:
        rec["errors"].append("XML_PARSE_FAILED"); report["profiles"][p.name]=rec; overall=False; continue
    entries=[]
    for i,e in enumerate(tr.getroot()):
        typ=tn(e.tag)
        if typ=="Workshop":
            entries.append({"index":i,"type":"Workshop","id":e.attrib.get("id",""),"name":e.attrib.get("name","")})
        elif typ=="Local":
            entries.append({"index":i,"type":"Local","id":"","name":e.attrib.get("name","")})
        elif typ=="Vanilla":
            entries.append({"index":i,"type":"Vanilla","id":"","name":"Vanilla"})
    rec["entries"]=entries
    if not entries or entries[0]["type"]!="Vanilla":rec["errors"].append("VANILLA_NOT_FIRST")
    ids=[x["id"] for x in entries if x["type"]=="Workshop"]
    if len(ids)!=len(set(ids)):rec["errors"].append("DUPLICATE_WORKSHOP_ID")
    for wid in ids:
        if collection_ids and wid not in collection_ids:
            rec["errors"].append(f"WORKSHOP_NOT_IN_CURATED_COLLECTION:{wid}")
    names=[x["name"] for x in entries if x["type"]=="Local"]
    if len(names)!=len(set(names)):rec["errors"].append("DUPLICATE_LOCAL_PACKAGE")

    pos_id={x["id"]:x["index"] for x in entries if x["type"]=="Workshop"}
    pos_local={x["name"]:x["index"] for x in entries if x["type"]=="Local"}

    # Local names must resolve exactly.
    for name in names:
        if name not in locals:rec["errors"].append(f"LOCAL_NOT_FOUND:{name}")

    def check_deps(owner_label,owner_pos,deps):
        for d in deps:
            if str(d.get("isoptional","False")).lower()=="true":continue
            depid=(d.get("ids") or "").strip()
            if not depid:continue
            dep_pos=pos_id.get(depid)
            item={"owner":owner_label,"dep":depid,"order":d.get("order","None"),"owner_pos":owner_pos,"dep_pos":dep_pos,"pass":True}
            if dep_pos is None:
                item["pass"]=False;rec["errors"].append(f"MISSING_REQUIRED:{owner_label}->{depid}")
            else:
                order=d.get("order","None")
                if order=="Below" and not (dep_pos>owner_pos):
                    item["pass"]=False;rec["errors"].append(f"ORDER_BELOW:{owner_label}->{depid}")
                elif order=="Above" and not (dep_pos<owner_pos):
                    item["pass"]=False;rec["errors"].append(f"ORDER_ABOVE:{owner_label}->{depid}")
            rec["dependency_checks"].append(item)

    for e in entries:
        if e["type"]=="Workshop":
            m=workshop.get(e["id"])
            if m is None:
                rec["errors"].append(f"WORKSHOP_FILELIST_NOT_FOUND:{e['id']}")
            else:check_deps("Workshop:"+e["id"],e["index"],m["dependencies"])
        elif e["type"]=="Local":
            lm=locals.get(e["name"])
            if lm:check_deps("Local:"+e["name"],e["index"],lm["meta"]["dependencies"])

    # Composition sanity.
    idset=set(ids)
    if "2936760984" in idset and "3846673823" in idset:rec["errors"].append("BOTH_REAL_SONAR_OLD_AND_COMMUNITY")
    if "3755729681" in idset and "3846673823" in idset:rec["errors"].append("BOTH_SONAR_ROUTES")
    if "3454053631" in idset and any(x in idset for x in ("2995424153","3000949045","3008781099")):rec["errors"].append("EK_DEFINITIVE_WITH_REMASTERED")
    if "3454053631" in idset and "2764968387" in idset:rec["errors"].append("EK_DEFINITIVE_WITH_EA")
    if "2954637344" in idset and "2764968387" in idset:rec["errors"].append("VWO_WITH_EA")
    if "3028141718" in idset and "2764968387" in idset:rec["warnings"].append("COL_WITH_EA_REQUIRES_INTENTIONAL_COMBO")
    if "2532991202" in idset:rec["warnings"].append("DYNAMICEUROPA_NO_DLC_ROUTE_ONLY")
    if "3702794488" in idset:rec["errors"].append("IQI_CURRENT_CSHARP_REFERENCE_POLLUTION")

    rec["pass"]=not rec["errors"]
    overall=overall and rec["pass"]
    report["profiles"][p.name]=rec

report["pass"]=overall
(base/"profiles"/"PROFILE_VALIDATION_V4.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"pass":overall,"profiles":{k:{"pass":v["pass"],"errors":v["errors"],"warnings":v["warnings"],"deps":len(v["dependency_checks"])} for k,v in report["profiles"].items()}},ensure_ascii=False,indent=2))
if not overall:raise SystemExit(2)
