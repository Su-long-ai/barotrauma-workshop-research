import pathlib,sys,re,json,xml.etree.ElementTree as ET

APPID="602960"
IDS=["2995424153","3000949045","3008781099"]
TERMS=["railgun","homing","nuclear","drone","walker","turret","cannon","shell","flak","armor piercing","loader","grappl","label","proximity","explosive","piercing"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"optional_cn_coverage"
out.mkdir(parents=True,exist_ok=True)

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def lang(rr):
    b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
    if "english" in b:return "en"
    return "other"
def maps(wid):
    md=root/wid; res={"en":{},"zh":{}}
    fl=parse(md/"filelist.xml")
    if not fl:return res
    for e in fl.getroot().iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]); tt=parse(p) if p.exists() else None
        if not tt:continue
        l=lang(tt.getroot())
        if l not in res:continue
        for n in tt.getroot().iter():
            if n is tt.getroot() or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            res[l][k]="".join(n.itertext()).strip()
    return res

report={}
for wid in IDS:
    m=maps(wid); pairs=[]
    for k,en in m["en"].items():
        zh=m["zh"].get(k)
        if not zh:continue
        low=en.lower()
        hits=[t for t in TERMS if t in low]
        if hits:
            pairs.append({"key":k,"en":en,"zh":zh,"terms":hits})
    report[wid]=pairs
(out/"EK_TERM_CONTEXT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
