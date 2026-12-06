import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections
APPID="602960";ROOT_ID="3822006749";PATCH_ID="3831027736"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"
def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/");s=re.sub(r"^%ModDir%/?","",s,flags=re.I);return md/pathlib.PurePosixPath(s)
def lang(rr):
    b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
    if "english" in b:return "en"
    return "other"
def maps(wid):
    md=sr/wid;res={"en":{},"zh":{}}
    fl=parse(md/"filelist.xml")
    for e in fl.getroot().iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]);tt=parse(p) if p.exists() else None
        if not tt:continue
        l=lang(tt.getroot())
        if l not in res:continue
        for n in tt.getroot().iter():
            if n is tt.getroot() or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            res[l][k]="".join(n.itertext()).strip()
    return res
root=maps(ROOT_ID);patch=maps(PATCH_ID)
en=root["en"];zh=patch["zh"];missing=sorted(set(en)-set(zh))
def group(k):
    p=k.split(".")
    if k.startswith("kaio.guide."):return "guide"
    if k.startswith("kaio.orerun.") or "orerun" in k:return "ore_run"
    if k.startswith("kaio.prosthfit.") or "prosthfit" in k:return "prosthetic"
    if k.startswith("GUI.tooltips.miningcrew") or "miningcrew" in k:return "mining_crew"
    if k.startswith("GUI.tooltips.combattweaks") or "combattweaks" in k:return "combat"
    if k.startswith("GUI.tooltips.crewradio") or "crewradio" in k:return "crew_radio"
    if k.startswith("GUI.tooltips.") or k.startswith("GUI."):return "gui_settings"
    if k.startswith("order"):return "orders"
    if k.startswith("kaio.hostwarn") or k.startswith("kaio.needcsharp"):return "host_csharp"
    if k.startswith("kaio."):return "kaio_misc"
    return "other"
groups=collections.defaultdict(list)
for k in missing:groups[group(k)].append({"key":k,"english":en[k]})
report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "root_en":en,
 "old_patch_zh":zh,
 "missing_groups":dict(groups),
 "missing_count":len(missing),
 "covered_pairs":[{"key":k,"english":en[k],"chinese":zh[k]} for k in sorted(set(en)&set(zh))]
}
(out/"KUBEK_TRANSLATION_CONTEXT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"missing_count":len(missing),"groups":{k:len(v) for k,v in groups.items()},
"covered_samples":report["covered_pairs"][:80]},ensure_ascii=False,indent=2))
