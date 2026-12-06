import csv, json, pathlib, re, datetime, collections, math, unicodedata

ROOT = pathlib.Path(r"D:\baro_mod_sources\barotrauma-workshop-research")
SRC = ROOT / "data" / "candidate_universe" / "DUAL_TOP1000_MERGED_1488.csv"
DIR = ROOT / "data" / "candidate_refresh_2026-12-06"
DETAILS = json.loads((DIR / "STEAM_DETAILS_1488.json").read_text(encoding="utf-8"))
BYD = {d.get("publishedfileid"): d for d in DETAILS}
with SRC.open(encoding="utf-8-sig", newline="") as f:
    BASE = list(csv.DictReader(f))

RELEASE = int(datetime.datetime(2026, 12, 2, tzinfo=datetime.timezone.utc).timestamp())
Y2026 = int(datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
Y2025 = int(datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc).timestamp())

obsolete_title_re = re.compile(r"(?:\[[^\]]*(?:deprecated|outdated|unmaintained|discontinued|abandoned|archived|legacy)[^\]]*\]|\([^\)]*(?:deprecated|outdated|unmaintained|discontinued|abandoned|archived|legacy)[^\)]*\)|\b(?:deprecated|outdated|unmaintained|discontinued|abandoned|archived)\b|\blegacy version\b)", re.I)
obsolete_desc_re = re.compile(r"\b(no longer maintained|this mod is deprecated|this mod is outdated|this mod has been abandoned|archived and no longer|not maintained anymore|development has stopped|no longer updated)\b", re.I)
translation_title_re = re.compile(r"\b(translation|localization|localisation|language pack|chinese pack|chinese translation|cn patch|cn translation|zh-cn|simplified chinese patch)\b", re.I)
patch_title_re = re.compile(r"\b(compatibility patch|compat patch|compatch|compatibility fix|patch)\b", re.I)
framework_title_re = re.compile(r"\b(framework|library|api|linker|dependency)\b", re.I)
latest_re = re.compile(r"\b1\.15(?:\.\d+){0,2}\b|home\s*&\s*harbor|home and harbor", re.I)
id_re = re.compile(r"(?<!\d)(\d{8,12})(?!\d)")

obsolete_cn_title_terms = [
    "\u5df2\u5f03\u7528", "\u4e0d\u518d\u7ef4\u62a4", "\u505c\u6b62\u7ef4\u62a4",
    "\u505c\u6b62\u66f4\u65b0", "\u5df2\u5e9f\u5f03", "\u5df2\u8fc7\u65f6"
]
obsolete_cn_desc_terms = [
    "\u672c\u6a21\u7ec4\u4e0d\u518d\u7ef4\u62a4", "\u672cmod\u4e0d\u518d\u7ef4\u62a4",
    "\u672c\u6a21\u7ec4\u505c\u6b62\u7ef4\u62a4", "\u672cmod\u505c\u6b62\u7ef4\u62a4",
    "\u672c\u6a21\u7ec4\u505c\u6b62\u66f4\u65b0", "\u672cmod\u505c\u6b62\u66f4\u65b0",
    "\u672c\u6a21\u7ec4\u5df2\u5e9f\u5f03", "\u672cmod\u5df2\u5e9f\u5f03"
]
translation_cn_terms = [
    "\u6c49\u5316", "\u6f22\u5316", "\u4e2d\u6587\u8865\u4e01", "\u7b80\u4e2d\u8865\u4e01",
    "\u7e41\u4e2d\u8865\u4e01", "\u7ffb\u8bd1\u8865\u4e01", "\u7ffb\u8b6f\u88dc\u4e01"
]
cn_evidence_terms = [
    "simplified chinese", "traditional chinese", "chinese translation", "chinese language",
    "support chinese", "supports chinese",
    "\u4e2d\u6587", "\u7b80\u4f53\u4e2d\u6587", "\u7c21\u9ad4\u4e2d\u6587",
    "\u7e41\u4f53\u4e2d\u6587", "\u7e41\u9ad4\u4e2d\u6587", "\u6c49\u5316", "\u6f22\u5316"
]

def norm_title(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"\[[^\]]*(?:legacy|deprecated|outdated|old|new|updated|update|fork|rework|remaster(?:ed)?|fix|fixed)[^\]]*\]", " ", s)
    s = re.sub(r"\([^\)]*(?:legacy|deprecated|outdated|old|new|updated|update|fork|rework|remaster(?:ed)?|fix|fixed)[^\)]*\)", " ", s)
    s = re.sub(r"\b(?:legacy|deprecated|outdated|updated|update|forked?|rework(?:ed)?|remaster(?:ed)?|fixed?|new)\b", " ", s)
    s = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", s)
    return " ".join(s.split())

def irank(r, key):
    try: return int(r[key])
    except: return 999999

def minrank(r):
    return min(irank(r, "TopRatedRank"), irank(r, "TotalUniqueSubscribersRank"))

def both(r):
    return r["InTopRated1000"] == "Y" and r["InTotalUniqueSubscribers1000"] == "Y"

def count_han(s):
    return sum(1 for ch in s if "\u4e00" <= ch <= "\u9fff")

rows = []
for src in BASE:
    wid = src["WorkshopId"]
    d = BYD.get(wid, {})
    title = d.get("title") or src.get("Title", "")
    desc = d.get("description", "") or ""
    low_title = title.lower()
    low_desc = desc.lower()
    tags = [x.get("tag", "") for x in d.get("tags", []) if isinstance(x, dict)]
    tagset = set(tags)
    result = int(d.get("result") or 0)
    updated = int(d.get("time_updated") or 0)

    explicit_obsolete = (
        bool(obsolete_title_re.search(title))
        or bool(obsolete_desc_re.search(desc[:4000]))
        or any(term in title for term in obsolete_cn_title_terms)
        or any(term in desc[:4000] for term in obsolete_cn_desc_terms)
    )
    broad_content_tags = {"Submarine", "Item", "Item assembly", "Total conversion", "Mission", "Monster", "Event set", "Gameplay mechanics", "Medical", "Weapons", "Equipment", "Environment", "Outpost", "Wreck", "Beacon station", "Ruin"}
    explicit_translation_title = bool(translation_title_re.search(title)) or any(term in title for term in translation_cn_terms)
    is_translation = explicit_translation_title or ("Language" in tagset and not bool(tagset & broad_content_tags))
    is_patch = bool(patch_title_re.search(title)) and not is_translation
    is_framework = bool(framework_title_re.search(title)) or wid in {"2559634234", "2852315967"}

    is_submarine = "Submarine" in tagset and not bool((tagset - {"Submarine", "Art", "QOL"}) & broad_content_tags)

    if result != 1:
        rough = "DROP_REMOVED_UNAVAILABLE"
        reason = f"Steam API result={result}"
    elif explicit_obsolete:
        rough = "DROP_EXPLICIT_OBSOLETE"
        reason = "Explicit deprecated/outdated/unmaintained/legacy signal in title or description"
    elif is_translation:
        rough = "SUPPORT_TRANSLATION"
        reason = "Language-tagged item or title identifies a translation/localization item"
    elif is_patch:
        rough = "SUPPORT_PATCH"
        reason = "Title identifies a patch/compatibility item"
    elif is_framework:
        rough = "SUPPORT_FRAMEWORK"
        reason = "Framework/library/API/linker dependency item"
    elif is_submarine:
        rough = "KEEP_SUBMARINE_LIBRARY"
        reason = "Primarily submarine-tagged candidate"
    else:
        rough = "KEEP_CONTENT_REVIEW"
        reason = "Content/QOL/mechanics candidate"

    if result != 1:
        compat = "UNAVAILABLE"
    elif latest_re.search(title + "\n" + desc):
        compat = "EXPLICIT_1_15_OR_HOME_HARBOR"
    elif updated >= RELEASE:
        compat = "UPDATED_AFTER_1_15_34_1_RELEASE"
    elif updated >= Y2026:
        compat = "UPDATED_IN_2026"
    elif updated >= Y2025:
        compat = "UPDATED_IN_2025"
    elif updated:
        compat = "STALE_PRE_2025"
    else:
        compat = "UNKNOWN"

    rows.append({
        "CandidatePoolIndex": src["CandidatePoolIndex"],
        "WorkshopId": wid,
        "Title": title,
        "TopRatedRank": src["TopRatedRank"],
        "TotalUniqueSubscribersRank": src["TotalUniqueSubscribersRank"],
        "InTopRated1000": src["InTopRated1000"],
        "InTotalUniqueSubscribers1000": src["InTotalUniqueSubscribers1000"],
        "UpdatedUTC": datetime.datetime.fromtimestamp(updated, datetime.timezone.utc).isoformat() if updated else "",
        "LifetimeSubscriptions": d.get("lifetime_subscriptions", ""),
        "Subscriptions": d.get("subscriptions", ""),
        "Favorites": d.get("favorited", ""),
        "Views": d.get("views", ""),
        "Tags": "; ".join(tags),
        "RoughDecision": rough,
        "RoughReason": reason,
        "CompatibilitySignal": compat,
        "NormalizedTitle": norm_title(title),
        "SteamURL": "https://steamcommunity.com/sharedfiles/filedetails/?id=" + wid,
        "Description": desc,
    })

# Primary categories for active content.
for r in rows:
    if r["RoughDecision"] == "KEEP_SUBMARINE_LIBRARY":
        r["PrimaryCategory"] = "Submarine"
        continue
    if r["RoughDecision"] != "KEEP_CONTENT_REVIEW":
        r["PrimaryCategory"] = ""
        continue
    tags = set(x.strip() for x in r["Tags"].split(";") if x.strip())
    t = (r["Title"] + " " + r["Description"]).lower()
    if "Total conversion" in tags:
        cat = "Total conversion / overhaul"
    elif "Monster" in tags or re.search(r"\b(creature|monster|husk|alien|fauna|beast)\b", t):
        cat = "Creatures / ecology"
    elif (tags & {"Mission","Outpost","Wreck","Beacon station","Ruin","Environment"}) or re.search(r"\b(mission|campaign|faction|outpost|wreck|beacon|ruin)\b", t):
        cat = "World / missions"
    elif "Medical" in tags or re.search(r"\b(medical|medicine|surgery|neurotrauma|health|drug|pharmacy)\b", t):
        cat = "Medical / survival"
    elif (tags & {"Weapons","Equipment"}) or re.search(r"\b(weapon|gun|armory|arsenal|ammo|armor|armour|turret)\b", t):
        cat = "Weapons / equipment"
    elif "Art" in tags or re.search(r"\b(texture|visual|sprite|animation|anime|waifu|sound|audio)\b", t):
        cat = "Visual / audio"
    elif (tags & {"Gameplay mechanics","QOL","Client-side","Server-side"}) or re.search(r"\b(ai|bot|automation|sonar|reactor|inventory|stack|craft|fabricat|repair|performance|fps)\b", t):
        cat = "Gameplay / QOL / systems"
    elif tags & {"Item","Item assembly"}:
        cat = "Items / crafting"
    else:
        cat = "Other"
    r["PrimaryCategory"] = cat

# Neutral evidence score for content only.
for r in rows:
    if r["RoughDecision"] != "KEEP_CONTENT_REVIEW":
        r["NeutralEvidenceScore"] = ""
        r["ReviewTier"] = ""
        continue
    mr = minrank(r)
    score = 0.0
    if both(r): score += 40
    score += max(0.0, 30.0 - min(mr, 1000) * 0.03)
    if r["CompatibilitySignal"] in {"UPDATED_AFTER_1_15_34_1_RELEASE", "EXPLICIT_1_15_OR_HOME_HARBOR"}:
        score += 30
    elif r["CompatibilitySignal"] == "UPDATED_IN_2026":
        score += 18
    elif r["CompatibilitySignal"] == "UPDATED_IN_2025":
        score += 8
    tier = "A" if score >= 65 else ("B" if score >= 48 else "C")
    r["NeutralEvidenceScore"] = round(score, 2)
    r["ReviewTier"] = tier

# Stage exactly once.
for r in rows:
    if r["RoughDecision"].startswith("DROP_"):
        stage = "DROP_OBVIOUS"
        stage_reason = r["RoughReason"]
    elif r["RoughDecision"].startswith("SUPPORT_"):
        stage = "SUPPORT_SEPARATE"
        stage_reason = r["RoughReason"]
    elif r["RoughDecision"] == "KEEP_CONTENT_REVIEW":
        stage = "REVIEW_NOW" if r["ReviewTier"] in {"A","B"} else "HOLD_SECONDARY"
        stage_reason = f"Content neutral evidence tier {r['ReviewTier']} score={r['NeutralEvidenceScore']}"
    else:
        strong = both(r) or minrank(r) <= 250 or r["CompatibilitySignal"] in {"UPDATED_AFTER_1_15_34_1_RELEASE","EXPLICIT_1_15_OR_HOME_HARBOR"}
        stage = "REVIEW_NOW" if strong else "HOLD_SECONDARY"
        stage_reason = "Submarine: both-board/top-250/post-release evidence" if strong else "Submarine: secondary evidence"
    r["StageDecision"] = stage
    r["StageReason"] = stage_reason

# Reference graph inside the 1488 universe.
byid = {r["WorkshopId"]: r for r in rows}
ids = set(byid)
edges = []
for r in rows:
    refs = []
    for x in id_re.findall(r["Description"]):
        if x in ids and x != r["WorkshopId"] and x not in refs:
            refs.append(x)
    for target in refs:
        edges.append({
            "SourceWorkshopId": r["WorkshopId"], "SourceTitle": r["Title"], "SourceType": r["RoughDecision"],
            "TargetWorkshopId": target, "TargetTitle": byid[target]["Title"], "TargetType": byid[target]["RoughDecision"],
            "SourceURL": r["SteamURL"], "TargetURL": byid[target]["SteamURL"]
        })

translations = collections.defaultdict(list)
patches = collections.defaultdict(list)
for e in edges:
    if e["SourceType"] == "SUPPORT_TRANSLATION":
        translations[e["TargetWorkshopId"]].append((e["SourceWorkshopId"], e["SourceTitle"]))
    elif e["SourceType"] == "SUPPORT_PATCH":
        patches[e["TargetWorkshopId"]].append((e["SourceWorkshopId"], e["SourceTitle"]))

# Language evidence for current queue.
for r in rows:
    if r["StageDecision"] != "REVIEW_NOW":
        r["LanguageEvidence"] = ""
        r["LanguageReason"] = ""
        r["ChineseDescriptionHanChars"] = ""
        r["MappedTranslationItems"] = ""
        r["MappedPatchItems"] = ""
        continue
    text = (r["Title"] + "\n" + r["Description"]).lower()
    direct = any(term in text for term in cn_evidence_terms)
    han = count_han(r["Description"])
    mapped = translations.get(r["WorkshopId"], [])
    if direct:
        le = "CN_DIRECT_EVIDENCE"
        lr = "Title/description explicitly mentions Chinese support/translation"
    elif mapped:
        le = "CN_PATCH_IN_1488"
        lr = "A translation/localization item in the 1488 universe references this mod"
    elif han >= 20:
        le = "CN_DESCRIPTION_EVIDENCE"
        lr = f"Description contains substantial Chinese text ({han} Han chars)"
    else:
        le = "NO_CN_EVIDENCE_YET"
        lr = "No direct Chinese evidence in refreshed Workshop metadata; not a fail yet"
    r["LanguageEvidence"] = le
    r["LanguageReason"] = lr
    r["ChineseDescriptionHanChars"] = han
    r["MappedTranslationItems"] = "; ".join(f"{a}:{b}" for a,b in mapped)
    r["MappedPatchItems"] = "; ".join(f"{a}:{b}" for a,b in patches.get(r["WorkshopId"], []))

# Same-title replacement families.
families = collections.defaultdict(list)
for r in rows:
    if len(r["NormalizedTitle"]) >= 4:
        families[r["NormalizedTitle"]].append(r)
family_rows = []
for key, grp in families.items():
    if len(grp) < 2:
        continue
    for r in grp:
        family_rows.append({
            "FamilyKey": key, "FamilySize": len(grp), "CandidatePoolIndex": r["CandidatePoolIndex"],
            "WorkshopId": r["WorkshopId"], "Title": r["Title"], "RoughDecision": r["RoughDecision"],
            "StageDecision": r["StageDecision"], "UpdatedUTC": r["UpdatedUTC"],
            "TopRatedRank": r["TopRatedRank"], "TotalUniqueSubscribersRank": r["TotalUniqueSubscribersRank"],
            "SteamURL": r["SteamURL"]
        })

fields = list(rows[0].keys())
with (DIR / "STAGED_1488_V3.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

for fn, stage in [
    ("REVIEW_NOW.csv", "REVIEW_NOW"),
    ("HOLD_SECONDARY.csv", "HOLD_SECONDARY"),
    ("SUPPORT_SEPARATE.csv", "SUPPORT_SEPARATE"),
    ("DROP_OBVIOUS.csv", "DROP_OBVIOUS"),
]:
    subset = [r for r in rows if r["StageDecision"] == stage]
    with (DIR / fn).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(subset)

if edges:
    with (DIR / "CANDIDATE_REFERENCE_GRAPH.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(edges[0])); w.writeheader(); w.writerows(edges)
if family_rows:
    with (DIR / "TITLE_FAMILIES_FOR_DEDUP.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(family_rows[0])); w.writeheader(); w.writerows(family_rows)

print("ROUGH", collections.Counter(r["RoughDecision"] for r in rows))
print("STAGES", collections.Counter(r["StageDecision"] for r in rows))
review = [r for r in rows if r["StageDecision"] == "REVIEW_NOW"]
print("REVIEW", len(review), "CONTENT", sum(r["RoughDecision"]=="KEEP_CONTENT_REVIEW" for r in review), "SUBMARINE", sum(r["RoughDecision"]=="KEEP_SUBMARINE_LIBRARY" for r in review))
print("CATEGORIES", collections.Counter(r["PrimaryCategory"] for r in review).most_common())
print("COMPAT", collections.Counter(r["CompatibilitySignal"] for r in review).most_common())
print("LANG", collections.Counter(r["LanguageEvidence"] for r in review).most_common())
print("REFERENCE_EDGES", len(edges), "UNIQUE_SOURCE", len({e["SourceWorkshopId"] for e in edges}), "UNIQUE_TARGET", len({e["TargetWorkshopId"] for e in edges}))
print("SUPPORT_LINKS", sum(e["SourceType"].startswith("SUPPORT_") for e in edges))
print("DUP_FAMILIES", len({r["FamilyKey"] for r in family_rows}), "DUP_ROWS", len(family_rows))
print("TOP_REFERENCED")
inc=collections.Counter(e["TargetWorkshopId"] for e in edges)
for wid,n in inc.most_common(25):
    print(wid, "|", n, "|", byid[wid]["Title"], "|", byid[wid]["RoughDecision"])
print("LANG_PATCH_EXAMPLES")
for r in [x for x in review if x["MappedTranslationItems"]][:25]:
    print(r["WorkshopId"], "|", r["Title"], "|", r["MappedTranslationItems"])
