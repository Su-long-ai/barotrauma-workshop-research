import json,pathlib,sys,xml.etree.ElementTree as ET,datetime
APPID="602960"
IDS=["2184257427","2772926011","3022590499","2532991202","2020332046","2911529819","3449453992","3696204435","2948537269"]
TARGETS={"dockingportwrecked","dockinghatchwrecked","thalamusbrain1","invisibleholder","piezocrystal","proteinbar","banana","Templars","op_Templars","exosuit_husk"}
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"world_exploration_2026-12-08"/"collision_probe"
out.mkdir(parents=True,exist_ok=True)

def lname(t): return t.split("}")[-1] if isinstance(t,str) else str(t)
def safe_xml(p):
    try:
        if p.stat().st_size>30*1024*1024:return None
        return ET.parse(p)
    except Exception:return None

records=[]
for wid in IDS:
    d=root/wid
    if not d.exists():continue
    title=""
    fl=d/"filelist.xml"
    if fl.exists():
        t=safe_xml(fl)
        if t:title=t.getroot().attrib.get("name","")
    for p in d.rglob("*.xml"):
        t=safe_xml(p)
        if not t:continue
        rel=str(p.relative_to(d)).replace(chr(92),"/")
        def walk(el,anc):
            ident=el.attrib.get("identifier")
            if ident in TARGETS:
                chain=[lname(x.tag) for x in anc]+[lname(el.tag)]
                under_override=any(lname(x.tag).lower()=="override" or str(x.attrib.get("override","")).lower() in ("true","1","yes") for x in anc)
                explicit=str(el.attrib.get("override","")).lower() in ("true","1","yes")
                xml=ET.tostring(el,encoding="unicode")
                records.append({
                  "WorkshopId":wid,"Title":title,"Identifier":ident,"File":rel,
                  "Path":"/".join(chain),"UnderOverride":under_override,
                  "ExplicitOverride":explicit,"ElementXML":xml[:8000]
                })
            for ch in list(el):walk(ch,anc+[el])
        walk(t.getroot(),[])

by={}
for r in records:by.setdefault(r["Identifier"],[]).append(r)
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"records":records,"by_identifier":by}
(out/"COLLISION_SEMANTICS_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
with (out/"COLLISION_SEMANTICS_V1.txt").open("w",encoding="utf-8") as f:
    for ident in sorted(by):
        f.write("## "+ident+"\n")
        for r in by[ident]:
            f.write("- "+r["WorkshopId"]+" "+r["Title"]+" | "+r["File"]+" | "+r["Path"]+" | under_override="+str(r["UnderOverride"])+" explicit_override="+str(r["ExplicitOverride"])+"\n")
            f.write(r["ElementXML"][:2500]+"\n\n")
print(json.dumps({k:[{"id":x["WorkshopId"],"title":x["Title"],"file":x["File"],"path":x["Path"],"under_override":x["UnderOverride"],"explicit_override":x["ExplicitOverride"]} for x in v] for k,v in by.items()},ensure_ascii=False,indent=2))
