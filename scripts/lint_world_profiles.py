import pathlib,sys,xml.etree.ElementTree as ET,json

ROOT=pathlib.Path(__file__).resolve().parents[1]
P=ROOT/"projects"/"world_exploration_2026-12-08"/"profiles"

IDS={
 "NW":"2184257427","MSW":"2772926011","LUA":"2559634234",
 "DE":"2532991202","SFB_OFFICIAL":"2907491279","SFB_ENHANCED":"3623856461",
 "MORE_CONTENT":"3696204435","MORE_OUTPOSTS":"2948537269","MORE_WRECKS":"2936642208","MORE_BEACONS":"2936649429",
 "DERELICTS":"3022590499","ADV":"2544952900","BEACONS_EXT":"2389600483",
 "TSM":"2852411866","ARE":"3218219821","ASTRO":"3745737955","BT":"2518816103",
 "AA":"3169653196","AA_CN":"2861028841","EA":"2764968387","EA_CN":"3736991687","BOS":"2776997644","SOFA":"2497415213"
}

LEGACY_NW_CN_OPTIONAL={
    "QYZ_AA_EXPERIMENTAL_V2.xml",
    "QYZ_WORLD_ADDITIVE_VARIETY_LAB_V1.xml",
    "QYZ_WORLD_ADDITIVE_VARIETY_LAB_V2.xml",
    "QYZ_WORLD_MAIN_PLUS_NEW_WRECKS_CANDIDATE_V2.xml",
    "QYZ_WORLD_MAIN_PLUS_NEW_WRECKS_CANDIDATE_V3.xml",
    "QYZ_WORLD_MAIN_TRIAL_V4.xml",
    "QYZ_WORLD_NEW_WRECKS_CANDIDATE_V1.xml",
}

errors=[];warnings=[];rows=[]
for p in sorted(P.glob("*.xml")):
    try: root=ET.parse(p).getroot()
    except Exception as e:
        errors.append(f"{p.name}: invalid XML: {e}"); continue
    mods=[]; local_names=[]; order_keys=[]
    for el in root:
        wid=el.attrib.get("id")
        if wid:
            mods.append(wid)
            order_keys.append("id:"+wid)
        if str(el.tag).lower()=="local" and el.attrib.get("name"):
            local_names.append(el.attrib.get("name"))
            order_keys.append("local:"+el.attrib.get("name"))
    s=set(mods)
    def err(msg): errors.append(f"{p.name}: {msg}")
    def warn(msg): warnings.append(f"{p.name}: {msg}")
    has_nw_cn = "QYZ New Wrecks CN Runtime 1.0" in local_names
    has_adv_cn_v10 = "QYZ ADV Beacon CN Runtime 1.0" in local_names
    has_adv_cn_v14 = "QYZ ADV Beacon CN Runtime 1.4" in local_names
    has_adv_cn = has_adv_cn_v10 or has_adv_cn_v14
    if IDS["NW"] in s and not has_nw_cn:
        if p.name in LEGACY_NW_CN_OPTIONAL:
            warn("historical profile predates QYZ New Wrecks CN Runtime 1.0; retained for provenance")
        else:
            err("profile contains New Wrecks but is missing QYZ New Wrecks CN Runtime 1.0")
    if has_nw_cn and not {IDS["NW"],IDS["LUA"]}.issubset(s):
        err("QYZ New Wrecks CN Runtime requires New Wrecks + LuaCs")
    if IDS["ADV"] in s and not has_adv_cn:
        err("profile contains ADV Beacon Stations but is missing a QYZ ADV Beacon CN Runtime")
    if has_adv_cn and not {IDS["ADV"],IDS["LUA"]}.issubset(s):
        err("QYZ ADV Beacon CN Runtime requires ADV Beacon Stations + LuaCs")
    if has_adv_cn_v10 and has_adv_cn_v14:
        err("profile must not stack ADV Beacon CN Runtime 1.0 and 1.4")
    if IDS["MSW"] in s and not {IDS["NW"],IDS["LUA"]}.issubset(s):
        err("Movable and Sellable Wrecks must not be enabled without New Wrecks + LuaCs")
    if IDS["SFB_OFFICIAL"] in s and IDS["SFB_ENHANCED"] in s:
        err("official and enhanced DynamicEuropa SFB implementations are alternatives")
    if IDS["MORE_CONTENT"] in s and ({IDS["MORE_OUTPOSTS"],IDS["MORE_WRECKS"],IDS["MORE_BEACONS"]} & s):
        err("More Content for Europa must replace, not stack with, its legacy component roots")
    if IDS["DERELICTS"] in s and IDS["NW"] in s:
        if "DERELICTS" not in p.stem.upper():
            err("Derelicts + New Wrecks collision is allowed only in explicit Derelicts lab")
        elif mods.index(IDS["DERELICTS"]) > mods.index(IDS["NW"]):
            err("Derelicts lab must place Derelicts above New Wrecks")
    if IDS["DE"] in s and "DE_" not in p.stem.upper() and "DYNAMIC" not in p.stem.upper():
        warn("DynamicEuropa present in profile whose name does not advertise DE isolation")
    if p.name=="QYZ_WORLD_MAIN_V2.xml":
        warn("superseded by MAIN V3 after current DLC evidence against Artifacts and Ruins Enhanced")
    if p.name=="QYZ_WORLD_MAIN_V3.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"]}
        if not req.issubset(s): err("strict MAIN V3 is missing a required current world baseline")
        if IDS["ARE"] in s: err("strict MAIN V3 must isolate Artifacts and Ruins Enhanced until its DLC fix lands")
        if IDS["BEACONS_EXT"] in s: err("strict MAIN V3 must keep Beacons Extended optional")
        if IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["NW"] in s:
            err("strict MAIN V3 contains candidate/experimental world content")
    if p.name=="QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml":
        if IDS["ARE"] not in s: err("ARE fix-pending profile must contain Artifacts and Ruins Enhanced")
    if p.name=="QYZ_AA_EXPERIMENTAL_V2.xml":
        warn("superseded by AA optional V1; retained for provenance")
    if p.name in {"QYZ_AA_EXPERIMENTAL_V3.xml","QYZ_WORLD_AA_OPTIONAL_V1.xml"}:
        req={IDS["AA"],IDS["AA_CN"],IDS["EA"],IDS["EA_CN"],IDS["NW"],IDS["LUA"]}
        if not req.issubset(s): err("AA V3/optional profile is missing AA/CN/EA/MAIN V6 closure")
        if IDS["MSW"] in s: err("AA V3/optional profile must remain on MAIN V6 without M&S")
        if mods.index(IDS["EA_CN"]) > mods.index(IDS["AA_CN"]):
            err("dedicated EA Chinese layer must stay above aggregate AA/EA translation pack")
        if mods.index(IDS["AA_CN"]) > mods.index(IDS["AA"]):
            err("aggregate AA Chinese support must stay above Anomalous Artefacts")
        if "QYZ Anomalous Artefacts CN Delta 1.0" not in local_names:
            err("AA V3/optional profile must retain QYZ AA CN delta")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("AA V3/optional profile must retain New Wrecks CN runtime")
        warn("superseded by AA Experimental V3; V2 retains M&S for provenance")
    if p.name=="QYZ_AA_EXPERIMENTAL_V3.xml":
        req={IDS["AA"],IDS["AA_CN"],IDS["EA"],IDS["EA_CN"],IDS["NW"],IDS["LUA"]}
        if not req.issubset(s): err("AA V3 is missing AA/CN/EA/New-Wrecks/LuaCs closure")
        if IDS["MSW"] in s: err("AA V3 must inherit MAIN V6 and keep M&S optional")
        if "QYZ Anomalous Artefacts CN Delta 1.0" not in local_names:
            err("AA V3 must include localization-owned QYZ AA CN Delta 1.0")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("AA V3 must retain New Wrecks CN Runtime 1.0")
        if mods.index(IDS["EA_CN"]) > mods.index(IDS["AA_CN"]):
            err("dedicated EA Chinese layer must stay above aggregate AA/EA translation pack")
        if mods.index(IDS["AA_CN"]) > mods.index(IDS["AA"]):
            err("aggregate AA Chinese support must stay above Anomalous Artefacts")
    if p.name=="QYZ_WORLD_MAIN_TRIAL_V4.xml":
        if IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s:
            err("MAIN_TRIAL V4 must not pull DLC-blocked world roots")
    if p.name=="QYZ_WORLD_MAIN_READY_V5.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["MSW"],IDS["LUA"]}
        if not req.issubset(s): err("MAIN_READY V5 is missing its historical New Wrecks + M&S closure")
        if IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["AA"] in s:
            err("MAIN_READY V5 contains experimental/DLC-blocked world roots")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("MAIN_READY V5 must include QYZ New Wrecks CN Runtime 1.0")
        warn("superseded by MAIN V6 for default use; V5 retains M&S for provenance")
    if p.name=="QYZ_WORLD_MAIN_V6.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["LUA"]}
        if not req.issubset(s): err("MAIN V6 is missing stable baseline, New Wrecks, or LuaCs")
        if IDS["MSW"] in s: err("MAIN V6 must keep Movable and Sellable Wrecks optional")
        if IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["AA"] in s:
            err("MAIN V6 contains experimental/DLC-blocked world roots")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("MAIN V6 must include QYZ New Wrecks CN Runtime 1.0")
    if p.name=="QYZ_WORLD_MAIN_V7.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["LUA"]}
        if not req.issubset(s): err("MAIN V7 is missing stable baseline, New Wrecks, or LuaCs")
        if IDS["MSW"] in s: err("MAIN V7 must keep Movable and Sellable Wrecks optional")
        if IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["AA"] in s:
            err("MAIN V7 contains experimental/DLC-blocked world roots")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("MAIN V7 must include QYZ New Wrecks CN Runtime 1.0")
        if not has_adv_cn_v14:
            err("MAIN V7 must use canonical QYZ ADV Beacon CN Runtime 1.4")
        if has_adv_cn_v10:
            err("MAIN V7 must not retain superseded QYZ ADV Beacon CN Runtime 1.0")
    if p.name=="QYZ_WORLD_MAIN_V8.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["LUA"],IDS["EA"],IDS["EA_CN"]}
        if not req.issubset(s): err("MAIN V8 is missing stable world/EA/LuaCs closure")
        if IDS["MSW"] in s or IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["AA"] in s:
            err("MAIN V8 contains optional/experimental world roots")
        required_local=[
            "QYZ Barotraumatic CN Delta 1.0.282",
            "QYZ New Wrecks CN Runtime 1.0",
            "QYZ ADV Beacon CN Runtime 1.4",
            "QYZ EA CN Delta 1.45",
        ]
        for name in required_local:
            if name not in local_names: err("MAIN V8 missing "+name)
        def before(a,b):
            return order_keys.index(a)<order_keys.index(b)
        checks=[
            ("id:"+IDS["NW"],"local:QYZ New Wrecks CN Runtime 1.0"),
            ("id:"+IDS["LUA"],"local:QYZ New Wrecks CN Runtime 1.0"),
            ("id:"+IDS["ADV"],"local:QYZ ADV Beacon CN Runtime 1.4"),
            ("id:"+IDS["LUA"],"local:QYZ ADV Beacon CN Runtime 1.4"),
            ("id:"+IDS["BT"],"local:QYZ Barotraumatic CN Delta 1.0.282"),
            ("id:3073925793","local:QYZ Barotraumatic CN Delta 1.0.282"),
            ("id:"+IDS["EA"],"local:QYZ EA CN Delta 1.45"),
            ("id:"+IDS["EA_CN"],"local:QYZ EA CN Delta 1.45"),
        ]
        if all(x in order_keys for pair in checks for x in pair):
            for dep,support in checks:
                if not before(dep,support): err("MAIN V8 dependency order violation: "+dep+" must precede "+support)
        if not has_adv_cn_v14 or has_adv_cn_v10:
            err("MAIN V8 must use only canonical ADV Beacon CN Runtime 1.4")
    if p.name=="QYZ_WORLD_BEACON_RICH_OPTIONAL_V3.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["LUA"],IDS["BEACONS_EXT"]}
        if not req.issubset(s): err("Beacon Rich Optional V3 is missing MAIN V6 or Beacons Extended")
        if IDS["MSW"] in s: err("Beacon Rich Optional V3 must not silently pull M&S back in")
        if IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["AA"] in s:
            err("Beacon Rich Optional V3 contains unrelated experimental/DLC-blocked world roots")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("Beacon Rich Optional V3 must retain New Wrecks CN Runtime 1.0")
    if p.name=="QYZ_WORLD_SOFA_OPTIONAL_V1.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["LUA"],IDS["SOFA"]}
        if not req.issubset(s): err("SOFA optional V1 is missing MAIN V6 or SOFA closure")
        if IDS["MSW"] in s: err("SOFA optional V1 must not silently pull M&S back in")
        if IDS["ARE"] in s or IDS["DE"] in s or IDS["MORE_CONTENT"] in s or IDS["AA"] in s:
            err("SOFA optional V1 contains unrelated experimental/DLC-blocked world roots")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("SOFA optional V1 must retain New Wrecks CN Runtime 1.0")
    if p.name=="QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["MSW"],IDS["LUA"]}
        if not req.issubset(s): err("OPTIONAL_SALVAGE V1 is missing New Wrecks/M&S/LuaCs closure")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("OPTIONAL_SALVAGE V1 must retain New Wrecks Chinese runtime support")
    if p.name=="QYZ_WORLD_BOS_OPTIONAL_V1.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["BOS"],IDS["LUA"]}
        if not req.issubset(s): err("BOS optional V1 is missing MAIN V6 or BOS closure")
        if mods.index(IDS["NW"]) > mods.index(IDS["BOS"]):
            err("BOS optional V1 must keep New Wrecks above BOS because two internal wreck names materially collide")
        if IDS["MSW"] in s: err("BOS optional V1 must stay on content-only MAIN V6, without M&S")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("BOS optional V1 must retain New Wrecks Chinese runtime support")
    if p.name=="QYZ_WORLD_MORE_CONTENT_TRIAL_V3.xml":
        req={IDS["TSM"],IDS["ASTRO"],IDS["BT"],IDS["ADV"],IDS["NW"],IDS["MORE_CONTENT"],IDS["LUA"]}
        if not req.issubset(s): err("More Content trial V3 is missing MAIN V6 or More Content")
        if IDS["MSW"] in s: err("More Content trial V3 must stay on MAIN V6 without M&S")
        if {IDS["MORE_OUTPOSTS"],IDS["MORE_WRECKS"],IDS["MORE_BEACONS"]} & s:
            err("More Content trial V3 must not stack legacy More-* component roots")
        if IDS["DE"] in s or IDS["ARE"] in s or IDS["AA"] in s:
            err("More Content trial V3 must isolate unrelated experimental world roots")
        if "QYZ New Wrecks CN Runtime 1.0" not in local_names:
            err("More Content trial V3 must retain New Wrecks Chinese runtime support")
    rows.append({"profile":p.name,"mods":len(mods),"ids":mods})

report={"profiles":rows,"errors":errors,"warnings":warnings}
out=ROOT/"projects"/"world_exploration_2026-12-08"/"profile_lint"
out.mkdir(parents=True,exist_ok=True)
(out/"WORLD_PROFILE_LINT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if errors: sys.exit(1)
