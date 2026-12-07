import json,pathlib,sys,collections,xml.etree.ElementTree as ET,datetime
APPID="602960"
IDS=["3791977913","2852411866","3218219821","3745737955","2518816103","2764968387","2184257427","3696204435","2544952900"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"world_exploration_2026-12-08"/"ember_definition_probe_v2";out.mkdir(parents=True,exist_ok=True)
SKIP_TAGS={"contentpackage","override","overrides","items","missions","jobs","npcsets","locationtypes","afflictions","factions","talents","talenttrees","structures","characters","randomevents","eventsets"}
def tag(t): return t.split("}")[-1].lower()
def ident(el): return el.attrib.get("identifier") or el.attrib.get("Identifier")
def parse(p):
    try:
        if p.stat().st_size>40*1024*1024:return None
        return ET.parse(p)
    except Exception:return None

mods={};defs=collections.defaultdict(list)
for wid in IDS:
    d=root/wid; title=""
    fl=d/"filelist.xml"
    if fl.exists():
        t=parse(fl)
        if t:title=t.getroot().attrib.get("name","")
    mods[wid]={"title":title,"exists":d.exists(),"definitions":0}
    if not d.exists():continue
    for p in d.rglob("*.xml"):
        t=parse(p)
        if not t:continue
        rel=str(p.relative_to(d)).replace(chr(92),"/")
        def walk(el,anc,ident_ancestor=False,under_override=False):
            low=tag(el.tag)
            is_override=low=="override" or str(el.attrib.get("override","")).lower() in ("true","1","yes")
            under=under_override or is_override
            i=ident(el)
            # A definition candidate is the outermost identifier-bearing element.
            # Once an identifier-bearing ancestor exists, descendants are treated as references/configuration.
            isdef=bool(i and not ident_ancestor and low not in SKIP_TAGS)
            if isdef:
                rec={"WorkshopId":wid,"Title":title,"Tag":low,"Identifier":i,"File":rel,
                     "UnderOverride":under,"Depth":len(anc),"Path":"/".join([tag(x.tag) for x in anc]+[low]),
                     "XML":ET.tostring(el,encoding="unicode")[:12000]}
                defs[(low,i.lower())].append(rec);mods[wid]["definitions"]+=1
            for ch in list(el):
                walk(ch,anc+[el],ident_ancestor or bool(i),under)
        walk(t.getroot(),[],False,False)

pairs=[]
for (tg,i),rows in defs.items():
    by=collections.defaultdict(list)
    for r in rows:by[r["WorkshopId"]].append(r)
    ks=sorted(by)
    for x in range(len(ks)):
        for y in range(x+1,len(ks)):
            a,b=ks[x],ks[y]
            if "3791977913" not in (a,b):continue
            ar,br=by[a],by[b]
            pairs.append({
                "Key":tg+":"+i,"A":a,"ATitle":mods[a]["title"],"B":b,"BTitle":mods[b]["title"],
                "AOverride":any(r["UnderOverride"] for r in ar),"BOverride":any(r["UnderOverride"] for r in br),
                "ARecords":ar[:5],"BRecords":br[:5]
            })
pairs.sort(key=lambda x:(not(x["AOverride"] or x["BOverride"]),x["Key"]))
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"mods":mods,"ember_pairs":pairs}
(out/"EMBER_OUTERMOST_DEFINITION_OVERLAP_V2.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
with (out/"EMBER_OUTERMOST_DEFINITION_OVERLAP_V2.md").open("w",encoding="utf-8") as f:
    f.write("# Europa Ember outermost-definition overlap V2\n\n")
    f.write(f"Ember overlap records: {len(pairs)}\n\n")
    for x in pairs:
        f.write(f"## {x['Key']}\n\n")
        f.write(f"- {x['A']} {x['ATitle']} override={x['AOverride']}\n")
        for r in x["ARecords"]: f.write(f"  - {r['File']} :: {r['Path']}\n")
        f.write(f"- {x['B']} {x['BTitle']} override={x['BOverride']}\n")
        for r in x["BRecords"]: f.write(f"  - {r['File']} :: {r['Path']}\n")
        f.write("\n")
print(json.dumps({
  "mods":mods,
  "ember_overlap_count":len(pairs),
  "override_involved":sum(1 for x in pairs if x["AOverride"] or x["BOverride"]),
  "keys":[x["Key"] for x in pairs]
},ensure_ascii=False,indent=2))
