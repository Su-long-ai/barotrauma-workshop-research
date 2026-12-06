import pathlib,sys,re,json,xml.etree.ElementTree as ET,datetime

APPID="602960"; IDS=["3073925793","3736991687"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"language_file_audit"
out.mkdir(parents=True,exist_ok=True)

PATTERNS={
"bt":["fractal","hammerhead","husk","trichordate","scav","mudraptor","praywhale","rift","iceshark","thalam","brute","undying","legacy"],
"ea":["deadeye","coalition","separatist","aftermarket","scar","shotgun","pistol","rifle","smg","component","modkit","researchstation"]
}
def tag(t):return t.split("}")[-1]
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def parse(p):
    try:return ET.parse(p)
    except:return None
def collect(wid, pats):
    md=root/wid
    tr=parse(md/"filelist.xml")
    result={"id":wid,"filelist":"","text_headers":[],"matches":[]}
    if not tr:return result
    result["filelist"]=ET.tostring(tr.getroot(),encoding="unicode")
    for el in tr.getroot().iter():
        if tag(el.tag).lower()!="text" or not el.attrib.get("file"):continue
        p=resolve(md,el.attrib["file"])
        tt=parse(p)
        if not tt:continue
        rr=tt.getroot()
        result["text_headers"].append({
          "file":str(p.relative_to(md)).replace("\\","/"),
          "root_tag":tag(rr.tag),"attrs":rr.attrib,
          "first_children":[{"tag":tag(ch.tag),"attrs":ch.attrib} for ch in list(rr)[:8]]
        })
        for node in rr.iter():
            if node is rr or len(list(node))>0:continue
            k=node.attrib.get("identifier") or tag(node.tag)
            v="".join(node.itertext()).strip()
            low=(k+" "+v).lower()
            if any(pat in low for pat in pats):
                result["matches"].append({"key":k,"value":v})
    # unique key/value
    seen=set();uniq=[]
    for x in result["matches"]:
        t=(x["key"],x["value"])
        if t not in seen:seen.add(t);uniq.append(x)
    result["matches"]=uniq
    return result

report={
"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
"barotraumatic_patch":collect("3073925793",PATTERNS["bt"]),
"ea_patch":collect("3736991687",PATTERNS["ea"])
}
(out/"TRANSLATION_TERM_CONTEXT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
 "bt_count":len(report["barotraumatic_patch"]["matches"]),
 "bt_matches":report["barotraumatic_patch"]["matches"][:250],
 "ea_count":len(report["ea_patch"]["matches"]),
 "ea_matches":report["ea_patch"]["matches"][:250],
 "headers":{
   "bt":report["barotraumatic_patch"]["text_headers"],
   "ea":report["ea_patch"]["text_headers"]
 }
},ensure_ascii=False,indent=2))
