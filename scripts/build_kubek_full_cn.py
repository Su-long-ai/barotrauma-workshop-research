import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections,html

APPID="602960";ROOT_ID="3822006749";SOURCE_ID="3847136078"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
delta=base/"local_support"/"QYZ_Kubek_CN_Delta_3.5.0"
out=base/"local_support"/"QYZ_Kubek_CN_Full_3.5.0"
(out/"Texts").mkdir(parents=True,exist_ok=True)

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def detect(rr,path):
    b=(" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name"))+" "+str(path)).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
    if "english" in b:return "en"
    return "other"
def collect(md):
    maps=collections.defaultdict(dict); fl=parse(md/"filelist.xml")
    if not fl:return maps
    for e in fl.getroot().iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]);tt=parse(p) if p.exists() else None
        if not tt:continue
        l=detect(tt.getroot(),p)
        for n in tt.getroot().iter():
            if n is tt.getroot() or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            maps[l][k]="".join(n.itertext()).strip()
    return maps
root=collect(sr/ROOT_ID); src=collect(sr/SOURCE_ID); d=collect(delta)
en=root.get("en",{}); rk=set(en)
srczh=src.get("zh",{}); dzh=d.get("zh",{})
merged={}
origin={}
for k in sorted(rk):
    if k in srczh:
        merged[k]=srczh[k];origin[k]="upstream-3.3.1-cn"
    if k in dzh:
        if k in merged: raise SystemExit(f"overlap between source and delta: {k}")
        merged[k]=dzh[k];origin[k]="qyz-3.5-delta"

missing=sorted(rk-set(merged));extra=sorted(set(merged)-rk)
if missing or extra:raise SystemExit(f"coverage mismatch missing={missing} extra={extra}")

# Compare placeholder tokens that must survive translation.
patterns=[
    r"\[[A-Za-z0-9_.-]+\]",
    r"\{[A-Za-z0-9_.:-]+\}",
    r"%[sdifq]",
]
def placeholders(s):
    out=[]
    for p in patterns: out.extend(re.findall(p,s or ""))
    return sorted(out)
ph_errors=[]
for k in sorted(rk):
    a=placeholders(en[k]);b=placeholders(merged[k])
    if a!=b:ph_errors.append({"key":k,"english":a,"chinese":b,"en_text":en[k],"zh_text":merged[k]})

# Write one exact current text file. ET handles XML escaping safely.
rootel=ET.Element("infotexts",{"language":"Simplified Chinese","nowhitespace":"false","translatedname":"中文（简体）"})
ov=ET.SubElement(rootel,"Override")
for k in sorted(rk):
    el=ET.SubElement(ov,k);el.text=merged[k]
ET.indent(rootel,space="  ")
ET.ElementTree(rootel).write(out/"Texts"/"SimplifiedChinese.xml",encoding="utf-8",xml_declaration=True)

filelist='''<?xml version="1.0" encoding="utf-8"?>
<contentpackage name="QYZ Kubek CN Full 3.5.0" modversion="1.0.0" corepackage="False" gameversion="1.15.34.1">
  <Dependency identifier="kubekai" names="Advanced AI - Smarter Bots (AI Mining Order)" ids="3822006749" SteamAppIds="" isoptional="False" order="Below" />
  <Text file="%ModDir%/Texts/SimplifiedChinese.xml" />
</contentpackage>
'''
(out/"filelist.xml").write_text(filelist,encoding="utf-8")

report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "root_id":ROOT_ID,"source_id":SOURCE_ID,"root_keys":len(rk),
 "reused_from_source":sum(v=="upstream-3.3.1-cn" for v in origin.values()),
 "from_qyz_delta":sum(v=="qyz-3.5-delta" for v in origin.values()),
 "full_keys":len(merged),"missing":missing,"extra":extra,
 "placeholder_errors":ph_errors,
 "contains_code_files":any(p.suffix.lower() in (".lua",".cs",".dll") for p in out.rglob("*") if p.is_file()),
}
report["pass"]=(len(merged)==len(rk)==298 and not missing and not extra and not ph_errors and not report["contains_code_files"])
(out/"VALIDATION.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
(out/"README.md").write_text("""# QYZ Kubek CN Full 3.5.0

Pure-text Simplified Chinese package for Kubek Advanced AI 3.5.0.

- Exactly the 298 current English text keys.
- Reuses only current-key translations from the newer 3.3.1 C# Chinese package.
- Adds the 3.5-only/current missing keys from the QYZ delta.
- Does **not** include or depend on the older Chinese package's Lua replacement modules.
- Does not modify AI behavior.
""",encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if not report["pass"]:raise SystemExit(2)
