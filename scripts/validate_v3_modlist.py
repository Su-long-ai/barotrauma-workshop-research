import pathlib,json,xml.etree.ElementTree as ET,datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
modlist=BASE/"decisions"/"QYZ_LATEST_CN_RICH_CAMPAIGN_V3.xml"
static=BASE/"cloud_static_v1"/"STATIC_AUDIT_V1.json"
localroot=BASE/"local_support"
out=BASE/"decisions"/"V3_VALIDATION.json"

doc=ET.parse(modlist);root=doc.getroot()
entries=[]
for idx,e in enumerate(list(root)):
    entries.append({"index":idx,"type":e.tag,"id":e.attrib.get("id",""),"name":e.attrib.get("name","")})
work=[e for e in entries if e["type"].lower()=="workshop"]
loc=[e for e in entries if e["type"].lower()=="local"]
van=[e for e in entries if e["type"].lower()=="vanilla"]

errors=[];checks={}
ids=[e["id"] for e in work]
checks["workshop_count"]=len(ids)
checks["unique_workshop_count"]=len(set(ids))
if len(ids)!=16:errors.append(f"expected 16 workshop entries, got {len(ids)}")
if len(ids)!=len(set(ids)):errors.append("duplicate Workshop IDs")
if len(van)!=1:errors.append(f"expected one Vanilla entry, got {len(van)}")

# local names must resolve against repo filelists.
local_packages={}
for d in localroot.iterdir():
    if not d.is_dir() or not (d/"filelist.xml").exists():continue
    rr=ET.parse(d/"filelist.xml").getroot()
    name=rr.attrib.get("name","")
    local_packages[name]={"dir":d.name,"dependencies":[dict(x.attrib) for x in rr.iter() if x.tag.lower().endswith("dependency")]}
checks["local_packages"]=local_packages
for e in loc:
    if e["name"] not in local_packages:errors.append(f"Local package name not found: {e['name']}")

# top-to-bottom list: a Below dependency must have a larger list index.
pos_by_id={e["id"]:e["index"] for e in work if e["id"]}
pos_by_local={e["name"]:e["index"] for e in loc}
dep_checks=[]

def check_dep(owner_label,owner_pos,d):
    depid=d.get("ids","")
    order=d.get("order","")
    if not depid:return
    depids=[x.strip() for x in depid.split(",") if x.strip()]
    for dep in depids:
        if dep not in pos_by_id:
            dep_checks.append({"owner":owner_label,"dep":dep,"order":order,"pass":False,"reason":"dependency missing"})
            errors.append(f"{owner_label}: dependency {dep} missing")
            continue
        dep_pos=pos_by_id[dep]
        ok=(order.lower()=="below" and dep_pos>owner_pos) or (order.lower()=="above" and dep_pos<owner_pos) or order=="" 
        dep_checks.append({"owner":owner_label,"dep":dep,"order":order,"owner_pos":owner_pos,"dep_pos":dep_pos,"pass":ok})
        if not ok:errors.append(f"{owner_label}: dependency order violated for {dep} ({order})")

# dependencies from current downloaded Workshop filelists.
j=json.loads(static.read_text(encoding="utf-8"))
for wid,m in j["mods"].items():
    if wid not in pos_by_id:continue
    for h in m.get("dependency_order_hints",[]):
        if h.get("tag")=="Dependency":check_dep(f"Workshop:{wid}",pos_by_id[wid],h.get("attrs",{}))

# dependencies from local delta filelists.
for name,meta in local_packages.items():
    if name not in pos_by_local:continue
    for d in meta["dependencies"]:check_dep(f"Local:{name}",pos_by_local[name],d)

# Explicit layering checks.
def require_above(a,b,label):
    pa=pos_by_local.get(a) if a in pos_by_local else pos_by_id.get(a)
    pb=pos_by_local.get(b) if b in pos_by_local else pos_by_id.get(b)
    ok=pa is not None and pb is not None and pa<pb
    checks[label]={"a":a,"b":b,"a_pos":pa,"b_pos":pb,"pass":ok}
    if not ok:errors.append(f"layering failed: {label}")

require_above("QYZ Barotraumatic CN Delta 1.0.282","3073925793","BT delta above upstream patch")
require_above("3073925793","2518816103","BT upstream patch above root")
require_above("QYZ EA CN Delta 1.45","3736991687","EA delta above upstream patch")
require_above("3736991687","2764968387","EA upstream patch above root")

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pass":not errors,"errors":errors,"checks":checks,"dependency_checks":dep_checks,"entries":entries}
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if errors:raise SystemExit("V3 VALIDATION FAILED")
