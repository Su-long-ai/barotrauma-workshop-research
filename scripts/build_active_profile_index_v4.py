import csv,pathlib,xml.etree.ElementTree as ET,json,datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
OUT=BASE/"profiles"/"subscription_sets_v4"
OUT.mkdir(parents=True,exist_ok=True)

ACTIVE=[
 ("NEUTRAL","decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V4.xml","A0","Neutral baseline; IQI removed for current LuaCs C# isolation"),
 ("BETTER_HEALTH_UI","profiles/QYZ_TEST_BETTERHEALTHUI_V4.xml","A1","UI layer on IQI-free neutral base"),
 ("KUBEK","profiles/QYZ_TEST_KUBEK_V4.xml","A1","AI layer; pure-text current CN; IQI-free base"),
 ("TACTICAL_SONAR","profiles/QYZ_TEST_TACTICAL_SONAR_V4.xml","A1","Tactical sonar route; IQI-free base"),
 ("BAROTRAUMA_3D","profiles/QYZ_TEST_BAROTRAUMA_3D_V4.xml","A1","Client-only 3D route; IQI-free base"),
 ("REAL_SONAR","profiles/QYZ_TEST_REAL_SONAR_V4.xml","B1","Real Sonar route; IQI-free base"),
 ("NTCS_ISOLATED","profiles/QYZ_TEST_NTCS_ISOLATED_V4.xml","B2","Medical isolation; IQI-free base"),
 ("EK_REMASTERED","profiles/QYZ_TEST_EK_REMASTERED_V4.xml","B2","EA replacement; audited Chinese trio; IQI-free base"),
 ("VWO_ISOLATED","profiles/QYZ_TEST_VWO_ISOLATED_V4.xml","C1","High-overlap weapon route; IQI-free base"),
 ("BAROVERHAUL_ISOLATED","profiles/QYZ_TEST_BAROVERHAUL_ISOLATED_V4.xml","C1","High-overlap overhaul; IQI-free base"),
 ("COL_ISOLATED","profiles/QYZ_TEST_COL_ISOLATED_V4.xml","C1","Highest-overlap combat route; IQI-free base"),
]

sizes={};collection_count=0
mf=BASE/"collection"/"COLLECTION_MANIFEST_VALIDATED_V1.csv"
with mf.open(encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f));collection_count=len(rows)
    for r in rows:
        try:sizes[r["WorkshopId"]]=int(r.get("LiveFileSize") or 0)
        except:sizes[r["WorkshopId"]]=0

rows=[];md=[
"# Active profile index V4","",
"Authoritative candidate index after removing Improved Quick Interactions (3702794488) from every active profile because its embedded IgnoresAccessChecksToAttribute pollutes later LuaCs C# compilations under the current toolchain.","",
"| Priority | Profile | Workshop items | Known Workshop size | Local packages | Purpose |",
"|---|---|---:|---:|---|---|"
]
for key,rel,priority,purpose in ACTIVE:
    p=BASE/rel;root=ET.parse(p).getroot()
    ids=[];locals=[]
    for e in root:
        tag=e.tag.split("}")[-1]
        if tag=="Workshop":ids.append(e.attrib.get("id",""))
        elif tag=="Local":locals.append(e.attrib.get("name",""))
    if "3702794488" in ids:raise SystemExit(f"{key}: IQI still present")
    total=sum(sizes.get(i,0) for i in ids);known=sum(sizes.get(i,0)>0 for i in ids)
    (OUT/f"{key}.txt").write_text("\n".join(ids)+"\n",encoding="utf-8")
    row={"Key":key,"Priority":priority,"Profile":rel,"WorkshopCount":len(ids),"KnownSizeCount":known,
         "WorkshopBytesKnown":total,"WorkshopMiBKnown":round(total/1048576,1),
         "LocalPackages":";".join(locals),"Purpose":purpose}
    rows.append(row)
    size=f"{total/1073741824:.2f} GiB" if total>=1073741824 else f"{total/1048576:.0f} MiB"
    md.append(f"| {priority} | {key} | {len(ids)} | {size} ({known}/{len(ids)} sized) | {', '.join(locals) if locals else '—'} | {purpose} |")
md += ["","## Boundary","",f"- Curated subscription collection remains {collection_count} items; IQI stays subscribed/available but is not in V4 active profiles.",
       "- V4 differs from its V3/V2 source profile only by removing Workshop ID 3702794488.",
       "- Promote V4 to local authority only after strict Windows Neutral-no-IQI runtime passes.",
       ""]
(BASE/"profiles"/"ACTIVE_PROFILE_INDEX_V4.md").write_text("\n".join(md),encoding="utf-8")
with (BASE/"profiles"/"ACTIVE_PROFILE_INDEX_V4.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(BASE/"profiles"/"ACTIVE_PROFILE_INDEX_V4.json").write_text(json.dumps({"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"profiles":rows},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(rows,ensure_ascii=False,indent=2))
