import csv,pathlib,xml.etree.ElementTree as ET,json,datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
PROFILES=BASE/"profiles"
OUT=PROFILES/"subscription_sets"
OUT.mkdir(parents=True,exist_ok=True)

ACTIVE=[
 ("NEUTRAL","decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V3.xml","A0","Neutral baseline"),
 ("BETTER_HEALTH_UI","profiles/QYZ_TEST_BETTERHEALTHUI_V2.xml","A1","Zero-new-definition UI layer"),
 ("KUBEK","profiles/QYZ_TEST_KUBEK_V3.xml","A1","Zero-new-definition AI layer; pure-text current CN"),
 ("TACTICAL_SONAR","profiles/QYZ_TEST_TACTICAL_SONAR_V3.xml","A1","Zero-new-definition sonar route"),
 ("BAROTRAUMA_3D","profiles/QYZ_TEST_BAROTRAUMA_3D_V3.xml","A1","Client-only 3D route"),
 ("REAL_SONAR","profiles/QYZ_TEST_REAL_SONAR_V3.xml","B1","Small-overlap sonar route"),
 ("NTCS_ISOLATED","profiles/QYZ_TEST_NTCS_ISOLATED_V3.xml","B2","Medical isolation before world-stack integration"),
 ("EK_REMASTERED","profiles/QYZ_TEST_EK_REMASTERED_V2.xml","B2","EA replacement; audited current Chinese trio"),
 ("VWO_ISOLATED","profiles/QYZ_TEST_VWO_ISOLATED_V3.xml","C1","High-overlap weapon route; isolate first"),
 ("BAROVERHAUL_ISOLATED","profiles/QYZ_TEST_BAROVERHAUL_ISOLATED_V3.xml","C1","High-overlap overhaul; isolate first"),
 ("COL_ISOLATED","profiles/QYZ_TEST_COL_ISOLATED_V3.xml","C1","Highest-overlap combat route; isolate first"),
]

# Live manifest has file sizes for curated Workshop objects.
collection_count=0
sizes={}
titles={}
p=BASE/"collection"/"COLLECTION_MANIFEST_VALIDATED_V1.csv"
if p.exists():
    with p.open(encoding="utf-8-sig",newline="") as f:
        all_manifest_rows=list(csv.DictReader(f))
        collection_count=len(all_manifest_rows)
        for r in all_manifest_rows:
            wid=r.get("WorkshopId","")
            try:sizes[wid]=int(r.get("LiveFileSize") or 0)
            except:sizes[wid]=0
            titles[wid]=r.get("LiveTitle") or r.get("Title") or ""

rows=[]; md=[
"# Active profile index V3",
"",
"Authoritative local-test index. Older V1/V2 files not listed here are historical/second-stage references, not the first-choice handoff profiles.",
"",
"| Priority | Profile | Workshop items | Known Workshop size | Local packages | Purpose |",
"|---|---|---:|---:|---|---|"
]
for key,rel,priority,purpose in ACTIVE:
    path=BASE/rel
    tr=ET.parse(path); root=tr.getroot()
    w=[]; local=[]
    for e in root:
        tag=e.tag.split("}")[-1]
        if tag=="Workshop":
            w.append((e.attrib.get("id",""),e.attrib.get("name","")))
        elif tag=="Local":
            local.append(e.attrib.get("name",""))
    ids=[x[0] for x in w]
    total=sum(sizes.get(i,0) for i in ids)
    known=sum(1 for i in ids if sizes.get(i,0)>0)
    (OUT/f"{key}.txt").write_text("\n".join(ids)+"\n",encoding="utf-8")
    rows.append({
      "Key":key,"Priority":priority,"Profile":rel,"WorkshopCount":len(ids),
      "KnownSizeCount":known,"WorkshopBytesKnown":total,"WorkshopMiBKnown":round(total/1048576,1),
      "LocalPackages":";".join(local),"Purpose":purpose
    })
    size=f"{total/1073741824:.2f} GiB" if total>=1073741824 else f"{total/1048576:.0f} MiB"
    md.append(f"| {priority} | {key} | {len(ids)} | {size} ({known}/{len(ids)} sized) | {', '.join(local) if local else '—'} | {purpose} |")

md += [
"",
"## Use",
"",
f"- Subscribe only the IDs from the selected profile set before its first smoke test; the full {collection_count}-item collection is not required.",
"- Copy only the LocalMod directories named by that profile.",
"- Profile XML remains the authority for visible load order.",
"- Known size is the current Steam Workshop file-size sum from the validated collection metadata; actual disk/network use can differ because Steam compression/cache behavior differs.",
"",
"## Test sequence",
"",
"NEUTRAL -> A1 routes one by one -> B1/B2 -> C1 isolated routes. Do not layer multiple experimental profiles until each passes alone.",
""
]
(BASE/"profiles"/"ACTIVE_PROFILE_INDEX_V3.md").write_text("\n".join(md),encoding="utf-8")
with (BASE/"profiles"/"ACTIVE_PROFILE_INDEX_V3.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=list(rows[0]);wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader();wr.writerows(rows)
(BASE/"profiles"/"ACTIVE_PROFILE_INDEX_V3.json").write_text(json.dumps({"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"profiles":rows},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(rows,ensure_ascii=False,indent=2))
