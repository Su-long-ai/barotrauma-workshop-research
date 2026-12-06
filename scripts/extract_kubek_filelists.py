import pathlib,sys,json,xml.etree.ElementTree as ET,datetime
APPID="602960";IDS=["3822006749","3847136078"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"/"KUBEK_FILELISTS_V1.json"
r={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"mods":{}}
for wid in IDS:
 p=sr/wid/"filelist.xml"
 root=ET.parse(p).getroot()
 r["mods"][wid]={"attrs":root.attrib,"xml":ET.tostring(root,encoding="unicode")}
out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(r,ensure_ascii=False,indent=2))
