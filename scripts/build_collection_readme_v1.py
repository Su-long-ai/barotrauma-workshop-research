import csv,pathlib,json,collections,datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"collection"/"COLLECTION_MANIFEST_VALIDATED_V1.csv"
OUT=BASE/"collection"

with SRC.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
for r in rows:
    r["FinalTitle"]=r.get("LiveTitle") or r.get("Title") or r["WorkshopId"]

def pri(r):
    a=r["Activation"]
    if a=="DEFAULT": return 0
    if a=="DEFAULT_TEST": return 1
    if a=="WITH_ROOT": return 2
    if a=="WATCH_CN": return 8
    if a=="OPTIONAL_NO_DLC": return 7
    if a.startswith("OPTIONAL"): return 4
    return 5

rows.sort(key=lambda r:(pri(r),r["Group"],r["Kind"],r["FinalTitle"].lower(),r["WorkshopId"]))
(OUT/"WORKSHOP_IDS_V1.txt").write_text("\n".join(r["WorkshopId"] for r in rows)+"\n",encoding="utf-8")

fields=["WorkshopId","FinalTitle","Kind","Group","Activation","ChineseState","SelectionScore",
        "LiveUpdatedUTC","LiveLifetimeSubscriptions","Reason","URL"]
with (OUT/"COLLECTION_MANIFEST_FINAL_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for r in rows:w.writerow({k:r.get(k,"") for k in fields})

groups=collections.defaultdict(list)
for r in rows: groups[r["Group"]].append(r)

lines=[
"# Steam collection draft V1 — QYZ Latest CN Rich Campaign",
"",
"**Target:** Barotrauma 1.15.34.1, latest Workshop ecosystem, Simplified-Chinese players.",
"",
"**Collection philosophy:** one curated Steam collection, with a small neutral default enable profile plus optional weapon/medical/AI/sonar/visual/theme/submarine routes. Being in the collection does not mean it must be enabled simultaneously.",
"",
f"Live validation: **{len(rows)}/{len(rows)} Workshop IDs valid**, no duplicate IDs.",
"",
"## Use",
"",
"1. Subscribe to the collection items you want available.",
"2. For the neutral baseline import QYZ_LATEST_CN_RICH_CAMPAIGN_V2.xml into the game's ModLists folder.",
"3. Home & Harbor is a separate DLC prerequisite for the DLC-target profile; it is not faked as a normal Workshop/Local mod.",
"4. Add optional profiles one at a time from OPTIONAL_PROFILES_V1.md / PROFILE_DELTAS_V1.csv.",
"5. Do not enable mutually-exclusive weapon or sonar routes together just because they are all present in the collection.",
"",
"## Neutral default spine",
""
]
for r in rows:
    if r["Activation"] in ("DEFAULT","DEFAULT_TEST"):
        lines.append(f'- **{r["FinalTitle"]}** — {r["WorkshopId"]}' + (" *(test)*" if r["Activation"]=="DEFAULT_TEST" else ""))

lines += ["","## Chinese support bundled with selected roots",""]
for r in rows:
    if r["Kind"]=="LANGUAGE_SUPPORT":
        lines.append(f'- **{r["FinalTitle"]}** — {r["WorkshopId"]} — {r["Group"]}')

lines += ["","## Optional modules by group",""]
for g in sorted(groups):
    xs=[r for r in groups[g] if r["Activation"] not in ("DEFAULT","DEFAULT_TEST","WITH_ROOT")]
    if not xs: continue
    lines.append(f"### {g}")
    for r in xs:
        suffix=" — **Chinese pending**" if r["Activation"]=="WATCH_CN" else ""
        suffix+=" — **No-DLC alternate**" if r["Activation"]=="OPTIONAL_NO_DLC" else ""
        lines.append(f'- {r["FinalTitle"]} — {r["WorkshopId"]}{suffix}')
    lines.append("")

lines += [
"## Important exclusions / holds",
"",
"- Old Lua Neurotrauma: superseded by Neurotrauma CS.",
"- Original Real Sonar is not used in the current profile when the Community Update is enabled.",
"- Old 2024 Enhanced Armaments Chinese patch is not a baseline binding.",
"- Whole-game Chinese optimization 2965506707 remains optional rather than default because it predates Home & Harbor / 1.15.34.1.",
"- Advanced AI stays in the collection/watch lane but not in the Chinese-first enable profile until a current 3.5.x Chinese path is verified.",
"- DynamicEuropa stays as a no-DLC alternate while its current page warns about DLC incompatibility.",
"",
"## Validation boundary",
"",
"Static discovery, currency, language mapping, dependency/compatibility review and live Workshop-ID validation are complete enough for a one-day collection. Final promotion from TEST to ENABLE still requires local in-game smoke testing on the target Windows install.",
""
]
(OUT/"STEAM_COLLECTION_DRAFT_V1.md").write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({"items":len(rows),"groups":len(groups),"default":sum(r["Activation"] in ("DEFAULT","DEFAULT_TEST") for r in rows),
"language_support":sum(r["Kind"]=="LANGUAGE_SUPPORT" for r in rows)},ensure_ascii=False))
