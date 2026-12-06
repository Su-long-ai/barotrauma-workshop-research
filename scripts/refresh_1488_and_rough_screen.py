import csv, json, pathlib, urllib.request, urllib.parse, time, datetime, re, collections

ROOT = pathlib.Path(r"D:\baro_mod_sources\barotrauma-workshop-research")
SRC = ROOT / "data" / "candidate_universe" / "DUAL_TOP1000_MERGED_1488.csv"
OUT = ROOT / "data" / "candidate_refresh_2026-12-06"
OUT.mkdir(parents=True, exist_ok=True)

with SRC.open(encoding="utf-8-sig", newline="") as f:
    base_rows = list(csv.DictReader(f))

ids = [r["WorkshopId"] for r in base_rows]
details = []
api_url = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"
headers = {"User-Agent": "Mozilla/5.0"}

for start in range(0, len(ids), 100):
    batch = ids[start:start+100]
    form = {"itemcount": len(batch)}
    for i, wid in enumerate(batch):
        form[f"publishedfileids[{i}]"] = wid
    data = urllib.parse.urlencode(form).encode()
    err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(api_url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=45) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            got = payload.get("response", {}).get("publishedfiledetails", [])
            details.extend(got)
            print(f"BATCH {start//100+1:02d}: requested={len(batch)} returned={len(got)}", flush=True)
            err = None
            break
        except Exception as e:
            err = repr(e)
            print("RETRY", start//100+1, attempt+1, err, flush=True)
            time.sleep(2*(attempt+1))
    if err:
        print("FAILED_BATCH", start//100+1, err, flush=True)
    time.sleep(0.35)

(OUT / "STEAM_DETAILS_1488.json").write_text(json.dumps(details, ensure_ascii=False, indent=2), encoding="utf-8")
byid = {d.get("publishedfileid"): d for d in details}

obsolete_re = re.compile(r"\b(deprecated|obsolete|discontinued|unmaintained|abandoned|archived|no longer maintained|legacy version|old version)\b|宸插純鐢▅鍋滄缁存姢|涓嶅啀缁存姢|搴熷純|杩囨椂", re.I)
translation_re = re.compile(r"\b(translation|localization|localisation|language pack|chinese translation|cn translation)\b|姹夊寲|涓枃缈昏瘧|绠€浣撲腑鏂噟绻侀珨涓枃|绻佷綋涓枃", re.I)
patch_re = re.compile(r"\b(compatibility patch|compat patch|compatch|patch for|compatibility fix|compatibility addon)\b|鍏煎琛ヤ竵|鍏煎鍖厊琛ヤ竵", re.I)
framework_re = re.compile(r"\b(framework|library|api|dependency|core library|modding toolkit)\b", re.I)
explicit_latest_re = re.compile(r"\b1\.15(?:\.\d+){0,2}\b|home\s*&\s*harbor|home and harbor", re.I)
old_version_re = re.compile(r"\b1\.(?:0|1[0-4])(?:\.\d+){0,2}\b", re.I)
complex_re = re.compile(r"\b(total conversion|overhaul|requires .*patch|incompatible with|do not use with|not compatible with|load order)\b|澶у瀷鏁村悎|鍏ㄨ浆鎹鍏ㄨ綁鎻泑涓嶅吋瀹箌鍔犺浇椤哄簭|杓夊叆闋嗗簭", re.I)

release_epoch = int(datetime.datetime(2026,12,2,tzinfo=datetime.timezone.utc).timestamp())
cut_2026 = int(datetime.datetime(2026,1,1,tzinfo=datetime.timezone.utc).timestamp())
cut_2025 = int(datetime.datetime(2025,1,1,tzinfo=datetime.timezone.utc).timestamp())

rows = []
for src in base_rows:
    wid = src["WorkshopId"]
    d = byid.get(wid, {})
    title = d.get("title") or src.get("Title","")
    desc = d.get("description","") or ""
    text = f"{title}\n{desc}"
    tags = [t.get("tag","") for t in d.get("tags",[]) if isinstance(t,dict)]
    tagset = set(tags)
    result = int(d.get("result") or 0)
    updated = int(d.get("time_updated") or 0)
    update_iso = datetime.datetime.fromtimestamp(updated, datetime.timezone.utc).isoformat() if updated else ""
    num_children = int(d.get("num_children") or 0)
    file_type = d.get("file_type","")
    
    is_obsolete = bool(obsolete_re.search(text))
    is_translation = bool(translation_re.search(text))
    is_patch = bool(patch_re.search(text))
    is_framework = bool(framework_re.search(text)) or title.lower().startswith("luacsforbarotrauma")
    is_submarine = "Submarine" in tagset
    is_total_conversion = "Total conversion" in tagset
    is_language_tag = "Language" in tagset
    is_complex = bool(complex_re.search(text)) or is_total_conversion
    explicit_latest = bool(explicit_latest_re.search(text))
    mentions_old = bool(old_version_re.search(text))
    
    if result != 1:
        rough = "DROP_REMOVED_UNAVAILABLE"
        reason = f"Steam API result={result}"
    elif is_obsolete:
        rough = "DROP_EXPLICIT_OBSOLETE"
        reason = "Title/description explicitly marks deprecated/obsolete/unmaintained/legacy-old version"
    elif is_translation or is_language_tag:
        rough = "SUPPORT_TRANSLATION"
        reason = "Translation/localization support item"
    elif is_patch:
        rough = "SUPPORT_PATCH"
        reason = "Compatibility/patch support item"
    elif is_framework:
        rough = "SUPPORT_FRAMEWORK"
        reason = "Framework/library/dependency item"
    elif is_submarine:
        rough = "KEEP_SUBMARINE_LIBRARY"
        reason = "Submarine item; keep in separate vessel library"
    else:
        rough = "KEEP_CONTENT_REVIEW"
        reason = "Active content/QOL/mechanics candidate"
    
    if result != 1:
        compat = "UNAVAILABLE"
    elif explicit_latest:
        compat = "EXPLICIT_1_15_OR_HOME_HARBOR"
    elif updated >= release_epoch:
        compat = "UPDATED_AFTER_1_15_34_1_RELEASE"
    elif updated >= cut_2026:
        compat = "UPDATED_IN_2026"
    elif updated >= cut_2025:
        compat = "UPDATED_IN_2025"
    elif updated:
        compat = "STALE_PRE_2025"
    else:
        compat = "UNKNOWN"
    
    rows.append({
        "CandidatePoolIndex": src.get("CandidatePoolIndex",""),
        "WorkshopId": wid,
        "Title": title,
        "TopRatedRank": src.get("TopRatedRank",""),
        "TotalUniqueSubscribersRank": src.get("TotalUniqueSubscribersRank",""),
        "InTopRated1000": src.get("InTopRated1000",""),
        "InTotalUniqueSubscribers1000": src.get("InTotalUniqueSubscribers1000",""),
        "SteamResult": result,
        "UpdatedUTC": update_iso,
        "Subscriptions": d.get("subscriptions",""),
        "LifetimeSubscriptions": d.get("lifetime_subscriptions",""),
        "Favorites": d.get("favorited",""),
        "LifetimeFavorites": d.get("lifetime_favorited",""),
        "Views": d.get("views",""),
        "StarRating": d.get("star_rating",""),
        "TotalVotes": d.get("total_votes",""),
        "FileSize": d.get("file_size",""),
        "NumChildren": num_children,
        "FileType": file_type,
        "Tags": "; ".join(tags),
        "RoughDecision": rough,
        "RoughReason": reason,
        "CompatibilitySignal": compat,
        "ExplicitLatestMention": "Y" if explicit_latest else "",
        "MentionsOldVersion": "Y" if mentions_old else "",
        "ComplexityFlag": "Y" if is_complex else "",
        "SteamURL": "https://steamcommunity.com/sharedfiles/filedetails/?id="+wid,
        "Description": desc,
    })

fields = list(rows[0].keys())
with (OUT / "REFRESHED_1488_ROUGH_SCREEN.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

# Separate actionable files.
for name, allowed in [
    ("ACTIVE_CONTENT_AND_SUBMARINES.csv", {"KEEP_CONTENT_REVIEW","KEEP_SUBMARINE_LIBRARY"}),
    ("SUPPORT_ITEMS.csv", {"SUPPORT_TRANSLATION","SUPPORT_PATCH","SUPPORT_FRAMEWORK"}),
    ("DROPPED_OBVIOUS.csv", {"DROP_REMOVED_UNAVAILABLE","DROP_EXPLICIT_OBSOLETE"}),
]:
    subset = [r for r in rows if r["RoughDecision"] in allowed]
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(subset)

dc = collections.Counter(r["RoughDecision"] for r in rows)
cc = collections.Counter(r["CompatibilitySignal"] for r in rows)
print("\nROUGH_DECISIONS")
for k,v in dc.most_common(): print(k,v)
print("\nCOMPAT_SIGNALS")
for k,v in cc.most_common(): print(k,v)
print("\nEXPLICIT_OBSOLETE_EXAMPLES")
for r in [x for x in rows if x["RoughDecision"]=="DROP_EXPLICIT_OBSOLETE"][:40]:
    print(r["WorkshopId"],"|",r["Title"],"|",r["UpdatedUTC"][:10])
print("\nUNAVAILABLE_EXAMPLES")
for r in [x for x in rows if x["RoughDecision"]=="DROP_REMOVED_UNAVAILABLE"][:30]:
    print(r["WorkshopId"],"|",r["Title"],"|result",r["SteamResult"])
print("\nTOP_ACTIVE_BY_RANK")
active = [x for x in rows if x["RoughDecision"] in {"KEEP_CONTENT_REVIEW","KEEP_SUBMARINE_LIBRARY"}]
def score(r):
    vals=[]
    for key in ("TopRatedRank","TotalUniqueSubscribersRank"):
        try: vals.append(int(r[key]))
        except: vals.append(999999)
    return min(vals)
for r in sorted(active,key=score)[:60]:
    print(r["CandidatePoolIndex"],"|",r["WorkshopId"],"|",r["Title"],"|",r["RoughDecision"],"|",r["CompatibilitySignal"])

