import pathlib,re,json,datetime,xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
IQI="3702794488"
MAPPING={
 "NEUTRAL":("decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V3.xml","decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V4.xml"),
 "BETTER_HEALTH_UI":("profiles/QYZ_TEST_BETTERHEALTHUI_V2.xml","profiles/QYZ_TEST_BETTERHEALTHUI_V4.xml"),
 "KUBEK":("profiles/QYZ_TEST_KUBEK_V3.xml","profiles/QYZ_TEST_KUBEK_V4.xml"),
 "TACTICAL_SONAR":("profiles/QYZ_TEST_TACTICAL_SONAR_V3.xml","profiles/QYZ_TEST_TACTICAL_SONAR_V4.xml"),
 "BAROTRAUMA_3D":("profiles/QYZ_TEST_BAROTRAUMA_3D_V3.xml","profiles/QYZ_TEST_BAROTRAUMA_3D_V4.xml"),
 "REAL_SONAR":("profiles/QYZ_TEST_REAL_SONAR_V3.xml","profiles/QYZ_TEST_REAL_SONAR_V4.xml"),
 "NTCS_ISOLATED":("profiles/QYZ_TEST_NTCS_ISOLATED_V3.xml","profiles/QYZ_TEST_NTCS_ISOLATED_V4.xml"),
 "EK_REMASTERED":("profiles/QYZ_TEST_EK_REMASTERED_V2.xml","profiles/QYZ_TEST_EK_REMASTERED_V4.xml"),
 "VWO_ISOLATED":("profiles/QYZ_TEST_VWO_ISOLATED_V3.xml","profiles/QYZ_TEST_VWO_ISOLATED_V4.xml"),
 "BAROVERHAUL_ISOLATED":("profiles/QYZ_TEST_BAROVERHAUL_ISOLATED_V3.xml","profiles/QYZ_TEST_BAROVERHAUL_ISOLATED_V4.xml"),
 "COL_ISOLATED":("profiles/QYZ_TEST_COL_ISOLATED_V3.xml","profiles/QYZ_TEST_COL_ISOLATED_V4.xml"),
}
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"iqi_id":IQI,"profiles":{}}
for key,(src_rel,dst_rel) in MAPPING.items():
    src=BASE/src_rel;dst=BASE/dst_rel
    tree=ET.parse(src);root=tree.getroot()
    before=[e.attrib.get("id") for e in root if e.tag.split("}")[-1]=="Workshop"]
    removed=[]
    for e in list(root):
        if e.tag.split("}")[-1]=="Workshop" and e.attrib.get("id")==IQI:
            root.remove(e);removed.append(IQI)
    after=[e.attrib.get("id") for e in root if e.tag.split("}")[-1]=="Workshop"]
    if removed != [IQI]:
        raise SystemExit(f"{key}: expected exactly one IQI removal, got {removed}")
    name=root.attrib.get("name",key)
    name=re.sub(r"\s+V[234]\s*$","",name).strip()+" V4"
    root.set("name",name)
    ET.indent(tree,space="  ")
    dst.parent.mkdir(parents=True,exist_ok=True)
    tree.write(dst,encoding="utf-8",xml_declaration=True)
    report["profiles"][key]={
      "source":src_rel,"output":dst_rel,"before_workshop_count":len(before),
      "after_workshop_count":len(after),"removed":removed,
      "other_ids_unchanged":before[:before.index(IQI)]+before[before.index(IQI)+1:]==after,
    }
(BASE/"profiles"/"V4_DERIVATION_REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
