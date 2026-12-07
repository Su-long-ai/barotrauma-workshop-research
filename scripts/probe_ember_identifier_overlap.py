import json,pathlib,sys,collections,xml.etree.ElementTree as ET,datetime
APPID="602960"
IDS=["3791977913","2852411866","3218219821","3745737955","2518816103","2764968387","2184257427","3696204435","2544952900"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"world_exploration_2026-12-08"/"ember_semantic_probe";out.mkdir(parents=True,exist_ok=True)
GLOBAL_TAGS={
"item","affliction","character","job","mission","missionprefab","eventset","eventprefab",
"locationtype","faction","talent","talenttree","npcset","npcprefab","humanprefab",
"structure","wreck","beaconstation","outpostmodule","mapgenerationparameters",
"outpostgenerationparameters","disembarkperk","containertag","enemysubmarine"
}
def tag(t):return t.split("}")[-1].lower()
def parse(p):
  try:
    if p.stat().st_size>40*1024*1024:return None
    return ET.parse(p)
  except Exception:return None
mods={};occ=collections.defaultdict(list)
for wid in IDS:
  d=root/wid; title=""
  fl=d/"filelist.xml"
  if fl.exists():
    t=parse(fl)
    if t:title=t.getroot().attrib.get("name","")
  mods[wid]={"title":title,"exists":d.exists(),"records":0}
  if not d.exists():continue
  for p in d.rglob("*.xml"):
    t=parse(p)
    if not t:continue
    rel=str(p.relative_to(d)).replace(chr(92),"/")
    def walk(el,anc,depth):
      low=tag(el.tag)
      ident=el.attrib.get("identifier") or el.attrib.get("Identifier")
      if ident and low in GLOBAL_TAGS:
        under=any(tag(x.tag)=="override" or str(x.attrib.get("override","")).lower() in ("true","1","yes") for x in anc)
        explicit=str(el.attrib.get("override","")).lower() in ("true","1","yes")
        key=(low,ident.lower())
        rec={"WorkshopId":wid,"Title":title,"Tag":low,"Identifier":ident,"File":rel,"Depth":depth,
             "UnderOverride":under,"ExplicitOverride":explicit,
             "XML":ET.tostring(el,encoding="unicode")[:5000]}
        occ[key].append(rec);mods[wid]["records"]+=1
      for ch in list(el):walk(ch,anc+[el],depth+1)
    walk(t.getroot(),[],0)
pairs=collections.defaultdict(lambda:{"SharedKeys":0,"OverrideSharedKeys":0,"Examples":[],"Records":[]})
for (tg,ident),rows in occ.items():
  by=collections.defaultdict(list)
  for r in rows:by[r["WorkshopId"]].append(r)
  ks=sorted(by)
  if len(ks)<2:continue
  for i in range(len(ks)):
    for j in range(i+1,len(ks)):
      a,b=ks[i],ks[j];v=pairs[(a,b)]
      v["SharedKeys"]+=1
      over=any(x["UnderOverride"] or x["ExplicitOverride"] for x in by[a]+by[b])
      if over:v["OverrideSharedKeys"]+=1
      if len(v["Examples"])<100:v["Examples"].append(tg+":"+ident)
      if len(v["Records"])<40:v["Records"].append({"key":tg+":"+ident,"a":by[a][:2],"b":by[b][:2]})
prows=[]
for (a,b),v in pairs.items():
  prows.append({"A":a,"ATitle":mods[a]["title"],"B":b,"BTitle":mods[b]["title"],**v})
prows.sort(key=lambda x:(-x["OverrideSharedKeys"],-x["SharedKeys"],x["A"],x["B"]))
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"mods":mods,"pairs":prows}
(out/"EMBER_IDENTIFIER_OVERLAP_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
with (out/"EMBER_IDENTIFIER_OVERLAP_V1.md").open("w",encoding="utf-8") as f:
  f.write("# Europa Ember deep identifier overlap\n\n")
  for x in prows:
    f.write(f"## {x['A']} {x['ATitle']} ↔ {x['B']} {x['BTitle']}\n\n")
    f.write(f"- shared global tag+identifier keys: {x['SharedKeys']}\n- override-involved: {x['OverrideSharedKeys']}\n")
    f.write("- examples: "+", ".join(x["Examples"])+"\n\n")
print(json.dumps([{k:x[k] for k in ("A","ATitle","B","BTitle","SharedKeys","OverrideSharedKeys","Examples")} for x in prows],ensure_ascii=False,indent=2))
