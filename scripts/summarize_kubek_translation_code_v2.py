import pathlib,sys,json,re,datetime
APPID="602960";ROOT="3822006749";PATCHES=["3828292242","3831027736","3847136078"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"/"KUBEK_TRANSLATION_CODE_SUMMARY_V2.json"

def read(p):
    try:return p.read_text(encoding="utf-8",errors="ignore")
    except:return ""
def lines(p):return read(p).splitlines()
def findfile(base,suffix):
    m=[p for p in base.rglob("*.lua") if str(p.relative_to(base)).replace("\\","/").lower().endswith(suffix.lower())]
    return m[0] if m else None
def ctx(txt,patterns,radius=5,maxn=120):
    ls=txt.splitlines();hits=[]
    pats=[re.compile(p,re.I) for p in patterns]
    used=set()
    for i,line in enumerate(ls):
        if any(p.search(line) for p in pats):
            a=max(0,i-radius);b=min(len(ls),i+radius+1)
            key=(a,b)
            if key in used:continue
            used.add(key)
            hits.append({"line":i+1,"context":"\n".join(f"{j+1:05d}: {ls[j]}" for j in range(a,b))})
            if len(hits)>=maxn:break
    return hits

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"root":{},"patches":{}}
rootbase=sr/ROOT
rootcfg=findfile(rootbase,"Client/configGui.lua")
if rootcfg:
    txt=read(rootcfg)
    report["root"]["configGui"]={
      "path":str(rootcfg.relative_to(rootbase)).replace("\\","/"),
      "lines":len(txt.splitlines()),
      "returns":[{"line":i+1,"text":l.strip()} for i,l in enumerate(txt.splitlines()) if re.match(r"\s*return\b",l) or "return {" in l][-80:],
      "module_assignments":[{"line":i+1,"text":l.strip()} for i,l in enumerate(txt.splitlines()) if re.search(r"^(?:local\s+)?[A-Za-z_][A-Za-z0-9_]*\s*=\s*\{",l)][:80],
      "tail":"\n".join(txt.splitlines()[-220:])
    }

for pid in PATCHES:
    base=sr/pid
    auto=findfile(base,"Autorun/KubekZh.lua")
    cfg=findfile(base,"KubekZh/configGui.lua")
    rec={}
    for label,p in [("autorun",auto),("configGui",cfg)]:
        if not p:continue
        txt=read(p)
        rec[label]={
          "path":str(p.relative_to(base)).replace("\\","/"),"lines":len(txt.splitlines()),
          "package_loaded_hits":ctx(txt,[r"package\.loaded",r"package\.preload",r"require\(",r"dofile",r"loadfile"],4,80),
          "textmanager_hits":ctx(txt,[r"TextManager",r"GUI\.tooltips",r"MENU",r"SECTION_TITLE",r"Reset crew choices",r"Shopping",r"Presets"],4,120),
          "first_120":"\n".join(txt.splitlines()[:120]),
          "tail_100":"\n".join(txt.splitlines()[-100:])
        }
    report["patches"][pid]=rec
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
 "root_lines":report.get("root",{}).get("configGui",{}).get("lines"),
 "root_returns":report.get("root",{}).get("configGui",{}).get("returns",[]),
 "patches":{pid:{k:{"path":v["path"],"lines":v["lines"],"package_loaded_hits":v["package_loaded_hits"][:20],"textmanager_hits":v["textmanager_hits"][:25]} for k,v in rec.items()} for pid,rec in report["patches"].items()}
},ensure_ascii=False,indent=2))
