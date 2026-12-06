import csv,pathlib,re,json,datetime,collections
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
V0=BASE/"decisions"/"DECISION_MATRIX_V0.csv"
SRC=BASE/"selection"/"MANUAL_SHORTLIST.csv"
OUT=BASE/"decisions"
with V0.open(encoding="utf-8-sig",newline="") as f: v0={r["WorkshopId"]:r for r in csv.DictReader(f)}
with SRC.open(encoding="utf-8-sig",newline="") as f: src={r["WorkshopId"]:r for r in csv.DictReader(f)}

# Preserve intentional route decisions from v0.
LOCK_PREFIX=("ROUTE_","PROFILE_","HOLD_","EXCLUDE_","NO_DLC_","OVERHAUL_")
THEME=re.compile(r"starcraft|touhou|xcom|blue archive|arknights|anime waifu|waifu|dead space|fallout|40k|icey|doki doki|少女前线|明日方舟|蔚蓝档案|碧蓝航线|美少女|萌化|角色mod|oc character|project moon",re.I)
SHIP=re.compile(r"\bclass\b|submarine|cruiser|dreadnought|battleship|carrier|transport ship|attack ship|yamato|dugong|humpback|u-\d|project dragoon|s\.a\.f\.s|blackfang|尼伯龙|大和号|战列舰|潜艇|级/",re.I)
COSMETIC=re.compile(r"wardrobe|character customizer|appearance|sprite|skin|costume|outfit|hair|aesthetics|美化|外观|衣柜",re.I)
TOOLING=re.compile(r"editor|gm menu|sandbox menu|debug|mod list|encyclopedia|图鉴|站点编辑器",re.I)

rows=[]
for wid,r in v0.items():
    s=src.get(wid,{})
    status=r["Status"]; reason=r["Reason"]
    title=r["Title"]; blob=" ".join([title,s.get("ShortDescription",""),s.get("Tags","")])
    cat=r.get("PrimaryCategory","")
    locked=status.startswith(LOCK_PREFIX) or status in ("DEFAULT_CANDIDATE","DEFAULT_CANDIDATE_RUNTIME_TEST")
    if not locked:
        if THEME.search(blob):
            status="PROFILE_THEME_CROSSOVER";reason="Strong thematic/crossover identity; retain as opt-in module, not universal default"
        elif cat=="SUBMARINES" or (SHIP.search(title) and not re.search(r"wreck|station",title,re.I)):
            status="PROFILE_SUBMARINE";reason="Ship choice is a player/loadout choice; curate in collection but do not force in default enabled stack"
        elif cat=="MEDICAL":
            status="PROFILE_MEDICAL_REVIEW";reason="Medical systems can redefine treatment/afflictions; keep in medical lane unless proven lightweight"
        elif cat=="AI_AUTOMATION":
            status="PROFILE_AI_REVIEW";reason="AI/crew behavior systems need dedicated compatibility and language review"
        elif cat=="JOBS_TALENTS":
            status="PROFILE_JOBS_TALENTS";reason="Talent/job changes overlap with broad overhauls; preserve as alternate lane"
        elif cat=="VISUAL_AUDIO_IMMERSION" or COSMETIC.search(blob):
            status="PROFILE_VISUAL_AUDIO";reason="Client/aesthetic/immersion choice; optional rather than mandatory"
        elif TOOLING.search(blob):
            status="PROFILE_TOOLING";reason="Utility/admin/editor tool, useful but not default campaign gameplay"
        elif cat=="TOTAL_CONVERSION_CROSSOVER":
            status="PROFILE_MAJOR_REVIEW";reason="Total-conversion-tagged content must be reviewed for stack-level overrides"
        elif cat=="COMBAT_WEAPONS":
            status="WEAPON_CONTENT_REVIEW";reason="Weapon/equipment content must be compared against selected major weapon route"
        elif cat=="CREATURES_BIOLOGY":
            status="CREATURE_CONTENT_REVIEW";reason="Creature/spawn content must be checked against Barotraumatic/event-manager overlap"
        elif cat in ("FOUNDATION_PERFORMANCE","QOL_UI"):
            status="DEFAULT_CANDIDATE_REVIEW";reason="Low-level/QOL lane suitable for default if runtime-safe"
        elif cat=="WORLD_MISSIONS":
            status="WORLD_CONTENT_REVIEW";reason="Additive world content candidate; check map/event overrides and text coverage"
        elif cat=="ENGINEERING_REACTOR":
            status="SYSTEM_CONTENT_REVIEW";reason="System/mechanics candidate; check identifier/override conflicts"
    rows.append({**r,"StatusV1":status,"ReasonV1":reason})

rows.sort(key=lambda r:(r["StatusV1"],-float(r["SelectionScore"] or 0),r["Title"]))
fields=list(rows[0].keys())
with (OUT/"DECISION_MATRIX_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
counts=dict(collections.Counter(r["StatusV1"] for r in rows))
summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "count":len(rows),"status_counts":counts,
 "default_lane":[r for r in rows if r["StatusV1"] in ("DEFAULT_CANDIDATE","DEFAULT_CANDIDATE_REVIEW","DEFAULT_CANDIDATE_RUNTIME_TEST")],
 "world_review":[r for r in rows if r["StatusV1"]=="WORLD_CONTENT_REVIEW"],
 "weapon_review":[r for r in rows if r["StatusV1"]=="WEAPON_CONTENT_REVIEW"],
 "creature_review":[r for r in rows if r["StatusV1"]=="CREATURE_CONTENT_REVIEW"],
}
(OUT/"DECISION_SUMMARY_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"count":len(rows),"status_counts":counts},ensure_ascii=False,indent=2))
