from pathlib import Path
import csv
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "projects/latest_unrestricted_cn_2026-12-07"
QOL = BASE / "qol"
PROFILES = sorted((QOL / "profiles").glob("*.xml"))

FIXED = "3847124130"
ORIGINAL = "3471496395"
IQI = "3702794488"
LUACS = "2559634234"
AI_GEAR = "3851478070"
KUBEK = "3822006749"
MISSING_NO = "3716489248"
MISSING_NO_CN_NAME = "QYZ Missing Entity Guard CN Compat"
MISSING_NO_CN = BASE / "local_support" / "QYZ_MissingEntityGuard_CN_Compat"
CHAR_CUSTOMIZER = "3726361404"
CHAR_CUSTOMIZER_CN_NAME = "QYZ In Game Character Customizer CN Compat"
CHAR_CUSTOMIZER_CN = BASE / "local_support" / "QYZ_InGameCharacterCustomizer_CN_Compat"
NO_DEBUG_CONSOLE = "2807566753"
DONT_CRASH = "3462357985"
NETWORK_TWEAKS = "3329396988"
DISCONNECT_GUARD = "2658872348"
KUBEK_CN_NAME = "QYZ Kubek CN Full 3.5.5"
OLD_KUBEK_CN_NAMES = {"QYZ Kubek CN Full 3.5.2", "QYZ Kubek CN Full 3.5.4"}
KUBEK_CN = BASE / "local_support" / "QYZ_Kubek_CN_Full_3.5.5"
OLD_SUIT_UP = "3768475510"
LET_ME_CRAFT = "3586526700"
LET_ME_CRAFT_CN = "3620327957"
STACK63 = "3775764508"
LMC_CN_NAME = "QYZ Let Me Craft It CN Delta 1.3.1"
FORBIDDEN_WAVE6_DEFAULT = {"2916504564", "3708348126", "3539579595", "2887170458", "2968120662"}
PRESS_R = "3413495302"
AUTO_RECYCLE = "3819670743"
RUIN_MAP = "3426396486"
OLD_RELOAD = "2887170458"
MP_CREW_MANAGER = "3584105566"
SIMPLE_PLANTS = "3701257910"
NO_ROLE_V2 = "2848335074"
SUIT_LIGHT = "3297568863"
EMO = "3258325564"
SLOTS12 = "2989335840"
NT_GUIDE = "3689560523"
PRESS_R_GE = "3457759775"
QUICKINV = "3603749650"
TMB = "3447054878"
SORT_CONTAINER = "2891181800"
ALL_JOBS_OLD = "3169182250"
ALL_JOBS_LUA = "3342076717"
FSD = "3721049839"
QUICK_SWAP = "3420322034"
RICHER_MERCHANT = "2754680120"
ORDER_TO_REST = "3497161557"
REPAIR_KEY = "2954442228"
GAIN_XP_JOB = "3574385658"
MORE_XP = "2778526865"
EXTRAXP = "2962582697"
LEVEL_CATCHUP = "3725585101"
GRID_INV = "3786457288"
ADV_INV = "3788673654"
BETTER_MERGE = "3406279065"
REPAIR_MARKERS = "3755568522"
UNCONSCIOUS_HB = "3189828754"
JANITOR = "3622045010"
IO_STORAGE = "3646358075"
MORE_ORDERS = "3574799606"
MO_CN_NAME = "QYZ More Orders CN Delta 1.2.2"
MO_CN = BASE / "local_support" / "QYZ_More_Orders_CN_Delta_1.2.2"
MEDICAL_ICONS = "3748775860"
MI_CN_NAME = "QYZ Medical Icons CN Delta 2.1.1"
MI_CN = BASE / "local_support" / "QYZ_Medical_Icons_CN_Delta_2.1.1"
CB_CN_NAME = "QYZ ConditionBars Fixed CN Delta 1.1"
CB_CN = BASE / "local_support" / "QYZ_ConditionBars_Fixed_CN_Delta_1.1"
BASE_REQUIRED = {
    "3848036735", "3621263586", "3623124595", "2811300302",
    "3783463427", "2518816103", "3218219821", "2772926011",
    "2389600483", "2544952900", "2764968387", "2852411866", LUACS,
}
errors = []

for path in PROFILES:
    root = ET.parse(path).getroot()
    ids = [n.attrib["id"] for n in root if n.tag == "Workshop"]
    locals_ = [n.attrib["name"] for n in root if n.tag == "Local"]
    if len(ids) != len(set(ids)):
        errors.append(f"{path.name}: duplicate Workshop IDs")
    required = set(BASE_REQUIRED)
    if FSD in ids and "ALTERNATIVE" in path.stem.upper():
        required.discard("2811300302")
    missing = sorted(required - set(ids))
    if missing:
        errors.append(f"{path.name}: lost V4 baseline IDs {missing}")
    if FSD in ids and "ALTERNATIVE" in path.stem.upper() and "2811300302" in ids:
        errors.append(f"{path.name}: FSD alternative profile must remove BetterFabricatorUI")
    if ORIGINAL in ids:
        errors.append(f"{path.name}: forbidden original ConditionBars {ORIGINAL}")
    if FIXED in ids and ORIGINAL in ids:
        errors.append(f"{path.name}: original+fixed ConditionBars coexist")
    if FIXED in ids and locals_.count(CB_CN_NAME) != 1:
        errors.append(f"{path.name}: fixed ConditionBars must carry exactly one {CB_CN_NAME}")
    if MORE_ORDERS in ids and locals_.count(MO_CN_NAME) != 1:
        errors.append(f"{path.name}: More Orders must carry exactly one {MO_CN_NAME}")
    if MEDICAL_ICONS in ids and locals_.count(MI_CN_NAME) != 1:
        errors.append(f"{path.name}: Medical Icons must carry exactly one {MI_CN_NAME}")
    if IQI in ids:
        errors.append(f"{path.name}: IQI {IQI} is forbidden by V4 C# isolation")
    if AI_GEAR in ids and OLD_SUIT_UP in ids:
        errors.append(f"{path.name}: AI Gear Up and superseded All Crew Suit Up coexist")
    if KUBEK in ids and locals_.count(KUBEK_CN_NAME) != 1:
        errors.append(f"{path.name}: Kubek profile must carry exactly one {KUBEK_CN_NAME}")
    if MISSING_NO in ids and locals_.count(MISSING_NO_CN_NAME) != 1:
        errors.append(f"{path.name}: Missing No profile must carry exactly one {MISSING_NO_CN_NAME}")
    if MISSING_NO_CN_NAME in locals_ and MISSING_NO not in ids:
        errors.append(f"{path.name}: Missing No CN compat must not appear without Workshop root {MISSING_NO}")
    if CHAR_CUSTOMIZER in ids and locals_.count(CHAR_CUSTOMIZER_CN_NAME) != 1:
        errors.append(f"{path.name}: Character Customizer profile must carry exactly one {CHAR_CUSTOMIZER_CN_NAME}")
    if CHAR_CUSTOMIZER_CN_NAME in locals_ and CHAR_CUSTOMIZER not in ids:
        errors.append(f"{path.name}: Character Customizer CN compat must not appear without Workshop root {CHAR_CUSTOMIZER}")
    stale_kubek = sorted(OLD_KUBEK_CN_NAMES.intersection(locals_))
    if stale_kubek:
        errors.append(f"{path.name}: stale Kubek support {stale_kubek} is forbidden; use {KUBEK_CN_NAME}")
    if PRESS_R in ids and OLD_RELOAD in ids:
        errors.append(f"{path.name}: Press R and held Hotkey Reload-Swap coexist")
    if MP_CREW_MANAGER in ids:
        errors.append(f"{path.name}: multiplayer crew manager is major-profile-only and forbidden in active QOL profiles")
    wave8_forbidden = [x for x in (NO_ROLE_V2, SUIT_LIGHT, EMO, SLOTS12) if x in ids]
    if wave8_forbidden:
        errors.append(f"{path.name}: Wave8 major/override HOLD candidate entered active QOL profile {wave8_forbidden}")
    if PRESS_R_GE in ids:
        errors.append(f"{path.name}: Press R GE patch is Guns Enhanced-profile-only, not an active neutral QOL root")
    if NT_GUIDE in ids:
        errors.append(f"{path.name}: NT Guide is NTCS-profile-only and CN-partial; do not put it in neutral QOL profiles")
    bad_wave6 = sorted(FORBIDDEN_WAVE6_DEFAULT.intersection(ids))
    if bad_wave6:
        errors.append(f"{path.name}: forbidden Wave6 default candidates present {bad_wave6}")
    if LET_ME_CRAFT in ids:
        if LET_ME_CRAFT_CN not in ids:
            errors.append(f"{path.name}: Let Me Craft root requires current CN patch {LET_ME_CRAFT_CN}")
        if locals_.count(LMC_CN_NAME) != 1:
            errors.append(f"{path.name}: Let Me Craft root requires exactly one {LMC_CN_NAME}")
    if SORT_CONTAINER in ids:
        errors.append(f"{path.name}: held Sort Container UI must not enter active profiles")
    if ALL_JOBS_OLD in ids:
        errors.append(f"{path.name}: held XML All Jobs See Reports must not enter active profiles")
    if ALL_JOBS_OLD in ids and ALL_JOBS_LUA in ids:
        errors.append(f"{path.name}: old XML and Lua All Jobs variants must never coexist")
    if QUICK_SWAP in ids:
        errors.append(f"{path.name}: Quick Swap Hand~Bag is held for LeftAlt collision")
    if RICHER_MERCHANT in ids or ORDER_TO_REST in ids or REPAIR_KEY in ids:
        errors.append(f"{path.name}: held Wave4 candidate entered active profile")
    if any(x in ids for x in (GAIN_XP_JOB, MORE_XP, EXTRAXP, GRID_INV, ADV_INV, BETTER_MERGE, UNCONSCIOUS_HB)):
        errors.append(f"{path.name}: held/major-profile Wave5 candidate entered active default profile")
    if JANITOR in ids:
        errors.append(f"{path.name}: held JanitorPlus must not enter active profiles")
    if IO_STORAGE in ids:
        errors.append(f"{path.name}: IO Storage is major-profile-only and must not enter default QOL profiles")
    if DONT_CRASH in ids:
        errors.append(f"{path.name}: broad Don't Crash protection is HOLD and must not enter active QOL profiles")
    if NETWORK_TWEAKS in ids:
        errors.append(f"{path.name}: global NetworkTweaks policy is HOLD under the QOL route")
    if QUICKINV in ids and TMB in ids:
        errors.append(f"{path.name}: QuickInventoryKeys and toomanybaro share Inventory.UpdateSlot; no first-pass combined profile")
    progression = [x for x in (LEVEL_CATCHUP, "3651612324", "2652506080", GAIN_XP_JOB, MORE_XP, EXTRAXP) if x in ids]
    if len(progression) > 1:
        errors.append(f"{path.name}: first-pass profile stacks progression/XP candidates {progression}")
    if (FIXED in ids or "3715230190" in ids or "3231293294" in ids or QUICKINV in ids or "3574799606" in ids or TMB in ids) and LUACS not in ids:
        errors.append(f"{path.name}: LuaCs missing")
    if ids.count(LUACS) != 1:
        errors.append(f"{path.name}: LuaCs must appear exactly once")

manifest = ET.parse(CB_CN / "filelist.xml").getroot()
deps = [e.attrib.get("ids") for e in manifest.findall("Dependency")]
if FIXED not in deps:
    errors.append("ConditionBars CN delta must depend on fixed Workshop ID 3847124130")
text_root = ET.parse(CB_CN / "Texts" / "SimplifiedChinese.xml").getroot()
override = text_root.find("Override")
required_text = {
    "ConditionBarsForInteractionLabels.ShowPlanterStats.DisplayName",
    "ConditionBarsForInteractionLabels.ShowPlanterStats.Tooltip",
    "ConditionBarsForInteractionLabels.ConditionBarOpacity.DisplayName",
    "ConditionBarsForInteractionLabels.ConditionBarOpacity.Tooltip",
}
present = {e.tag for e in list(override or [])}
if present != required_text:
    errors.append(f"ConditionBars CN keys mismatch: missing={sorted(required_text-present)} extra={sorted(present-required_text)}")

mo_manifest = ET.parse(MO_CN / "filelist.xml").getroot()
mo_deps = [e.attrib.get("ids") for e in mo_manifest.findall("Dependency")]
if MORE_ORDERS not in mo_deps:
    errors.append("More Orders CN delta must depend on Workshop ID 3574799606")
mo_root = ET.parse(MO_CN / "Texts" / "SimplifiedChinese.xml").getroot()
mo_override = mo_root.find("Override")
mo_settings = [
    "StaticOrderIconSize", "BroadcastEnabled", "BroadcastIncludeNPCs", "BroadcastKey",
    "BroadcastServerEnabled", "BroadcastRateLimitSeconds", "BroadcastPermissions", "LayoutDiagnostics",
]
mo_suffixes = ["DisplayName", "Description", "Tooltip", "DisplayCategory"]
mo_required = {f"More_x0020_Orders.{s}.{x}" for s in mo_settings for x in mo_suffixes}
mo_present = {e.tag for e in list(mo_override or [])}
if mo_present != mo_required:
    errors.append(f"More Orders CN keys mismatch: missing={sorted(mo_required-mo_present)} extra={sorted(mo_present-mo_required)}")

mi_manifest = ET.parse(MI_CN / "filelist.xml").getroot()
mi_deps = [e.attrib.get("ids") for e in mi_manifest.findall("Dependency")]
if MEDICAL_ICONS not in mi_deps:
    errors.append("Medical Icons CN delta must depend on Workshop ID 3748775860")
mi_root = ET.parse(MI_CN / "Texts" / "SimplifiedChinese.xml").getroot()
mi_override = mi_root.find("Override")
mi_required = {
    "medicalicons.ui.title","medicalicons.ui.subtitle","medicalicons.ui.workshop_title",
    "medicalicons.ui.workshop_hint","medicalicons.ui.workshop","medicalicons.ui.texturepack",
    "medicalicons.ui.item_count","medicalicons.ui.support_hint","medicalicons.ui.discussion",
    "medicalicons.ui.overlays","medicalicons.ui.overlay_count","medicalicons.ui.add",
    "medicalicons.ui.layer_pack","medicalicons.ui.layer_position","medicalicons.ui.remove",
    "medicalicons.ui.remove_hint","medicalicons.ui.preview","medicalicons.ui.sample_hint",
    "medicalicons.ui.apply","medicalicons.ui.cancel","medicalicons.ui.reset",
    "medicalicons.ui.scale_value","medicalicons.ui.x_value","medicalicons.ui.y_value",
    "medicalicons.ui.position_top_left","medicalicons.ui.position_top_right",
    "medicalicons.ui.position_bottom_left","medicalicons.ui.position_bottom_right",
    "medicalicons.ui.position_custom","medicalicons.ui.applied","medicalicons.ui.reset_done",
    "medicalicons.ui.startup_warning","medicalicons.ui.apply_failed",
    "medicalicons.ui.menu_unavailable","medicalicons.ui.command_help",
    "medicalicons.ui.startup_failed","medicalicons.ui.empty",
}
mi_present = {e.tag for e in list(mi_override or [])}
if mi_present != mi_required:
    errors.append(f"Medical Icons CN keys mismatch: missing={sorted(mi_required-mi_present)} extra={sorted(mi_present-mi_required)}")
mi_text = (MI_CN / "Texts" / "SimplifiedChinese.xml").read_text(encoding="utf-8")
for token in ("[count]", "[value]", "[error]"):
    if token not in mi_text:
        errors.append(f"Medical Icons CN delta lost placeholder {token}")

# Validate current Kubek 3.5.5 CN support closure.
if not (KUBEK_CN / "filelist.xml").exists() or not (KUBEK_CN / "Texts" / "SimplifiedChinese.xml").exists():
    errors.append("Kubek 3.5.5 CN support files missing")
else:
    kubek_manifest = ET.parse(KUBEK_CN / "filelist.xml").getroot()
    kubek_deps = {e.attrib.get("ids") for e in kubek_manifest.findall("Dependency")}
    if KUBEK not in kubek_deps:
        errors.append(f"Kubek 3.5.5 CN dependency mismatch: {sorted(kubek_deps)}")
    kubek_text = ET.parse(KUBEK_CN / "Texts" / "SimplifiedChinese.xml").getroot()
    kubek_override = kubek_text.find("Override")
    kubek_keys = [e.tag for e in list(kubek_override or [])]
    if len(kubek_keys) != 309 or len(set(kubek_keys)) != 309:
        errors.append(f"Kubek 3.5.5 CN key closure mismatch: total={len(kubek_keys)} unique={len(set(kubek_keys))}")

# Validate the client-only Missing No CN warning transpiler.
missing_no_files = [
    MISSING_NO_CN / "filelist.xml",
    MISSING_NO_CN / "ModConfig.xml",
    MISSING_NO_CN / "CSharp" / "Client" / "Plugin.cs",
]
if not all(p.exists() for p in missing_no_files):
    errors.append("Missing No CN compatibility source files missing")
else:
    missing_manifest = ET.parse(MISSING_NO_CN / "filelist.xml").getroot()
    missing_deps = {e.attrib.get("ids") for e in missing_manifest.findall("Dependency")}
    if MISSING_NO not in missing_deps:
        errors.append(f"Missing No CN compatibility dependency mismatch: {sorted(missing_deps)}")
    missing_config = ET.parse(MISSING_NO_CN / "ModConfig.xml").getroot()
    assemblies = missing_config.findall("Assembly")
    if len(assemblies) != 1 or assemblies[0].attrib.get("Target") != "Client" or assemblies[0].attrib.get("IsScript") != "true":
        errors.append("Missing No CN compatibility must be one client-only IsScript assembly")
    missing_source = (MISSING_NO_CN / "CSharp" / "Client" / "Plugin.cs").read_text(encoding="utf-8")
    missing_keys = re.findall(r'^\s*\["(.*?)"\]\s*=', missing_source, re.M)
    expected_missing_keys = {
        "Missing Entity Guard",
        "A network entity/event failed to load.\\n\\n",
        "Error: ",
        "Expected id: ",
        "Event id: ",
        "Entity id: ",
        "Missing Entity Guard skipped the broken event and let the vanilla event reader continue. The affected item or character may be missing, stale, naked, or otherwise desynced.",
        "open console",
        "i dont fucking care",
    }
    if len(missing_keys) != 9 or len(set(missing_keys)) != 9 or set(missing_keys) != expected_missing_keys:
        errors.append(f"Missing No CN warning literal map mismatch: count={len(missing_keys)} keys={missing_keys}")
    if "matched != LegacyWarningText.Count" not in missing_source or "AccessTools.Method(legacy, \"ShowWarning\")" not in missing_source:
        errors.append("Missing No CN legacy localization path lost fail-closed or exact ShowWarning target gate")
    if "FindType(\"GameClient\", \"Barotrauma.Networking.GameClient\")" not in missing_source or "FindType(\"ClientEntityEventManager\", \"Barotrauma.Networking.ClientEntityEventManager\")" not in missing_source:
        errors.append("Missing No CN current-client reflection fallback target map missing")
    if "ShowReportErrorWarning" not in missing_source or "TranspileReadEntityEvents" not in missing_source or "LastReadTranspilePatched = patched" not in missing_source:
        errors.append("Missing No CN current-client fail-soft patch/harness diagnostics missing")

# Validate the client-only Character Customizer CN UI patch.
character_customizer_files = [
    CHAR_CUSTOMIZER_CN / "filelist.xml",
    CHAR_CUSTOMIZER_CN / "ModConfig.xml",
    CHAR_CUSTOMIZER_CN / "CSharp" / "Client" / "Plugin.cs",
]
if not all(p.exists() for p in character_customizer_files):
    errors.append("Character Customizer CN compatibility source files missing")
else:
    cc_manifest = ET.parse(CHAR_CUSTOMIZER_CN / "filelist.xml").getroot()
    cc_deps = {e.attrib.get("ids") for e in cc_manifest.findall("Dependency")}
    if CHAR_CUSTOMIZER not in cc_deps:
        errors.append(f"Character Customizer CN dependency mismatch: {sorted(cc_deps)}")
    cc_config = ET.parse(CHAR_CUSTOMIZER_CN / "ModConfig.xml").getroot()
    cc_assemblies = cc_config.findall("Assembly")
    if len(cc_assemblies) != 1 or cc_assemblies[0].attrib.get("Target") != "Client" or cc_assemblies[0].attrib.get("IsScript") != "true":
        errors.append("Character Customizer CN compatibility must be one client-only IsScript assembly")
    cc_source = (CHAR_CUSTOMIZER_CN / "CSharp" / "Client" / "Plugin.cs").read_text(encoding="utf-8")
    cc_keys = re.findall(r'^\s*\["(.*?)"\]\s*=', cc_source, re.M)
    expected_cc_keys = {
        "Customize", "Customize character",
        "Customize Character", "Name", "Trait", "Save", "Revert",
        "Custom", "Open color picker",
        "Current", "New", "RGB / Hex", "#RRGGBB or [R],[G],[B]",
        "Color slots — left: load, right: store",
        "Left click: use color (empty slot stores it). Right click: store current color.",
        "Apply", "Cancel",
    }
    if len(cc_keys) != 17 or len(set(cc_keys)) != 17 or set(cc_keys) != expected_cc_keys:
        errors.append(f"Character Customizer CN literal map mismatch: count={len(cc_keys)} keys={cc_keys}")
    if "matchedAll = matched.Count == translations.Count" not in cc_source or "if (!matchedAll)" not in cc_source:
        errors.append("Character Customizer CN per-method fail-closed guard missing")
    if not all(x in cc_source for x in ("AddCustomizeButtonToRow", "OpenCustomizationWindow", "EnsureCustomColorButtons", "LocalizeColorPicker")):
        errors.append("Character Customizer CN target method map incomplete")

# Validate the two-key Let Me Craft live-patch closure.
lmc = BASE / "local_support" / "QYZ_Let_Me_Craft_It_CN_Delta_1.3.1"
if not (lmc / "filelist.xml").exists() or not (lmc / "Texts" / "SimplifiedChinese.xml").exists():
    errors.append("Let Me Craft QYZ CN delta files missing")
else:
    lmc_manifest = ET.parse(lmc / "filelist.xml").getroot()
    lmc_deps = {e.attrib.get("ids") for e in lmc_manifest.findall("Dependency")}
    if {LET_ME_CRAFT, LET_ME_CRAFT_CN} - lmc_deps:
        errors.append(f"Let Me Craft QYZ CN delta dependency mismatch: {sorted(lmc_deps)}")
    lmc_text = ET.parse(lmc / "Texts" / "SimplifiedChinese.xml").getroot()
    lmc_override = lmc_text.find("Override")
    lmc_expected = {
        "entityname.blueprint.safetyharness",
        "entitydescription.blueprint.safetyharness",
    }
    lmc_present = {e.tag for e in list(lmc_override or [])}
    if lmc_present != lmc_expected:
        errors.append(f"Let Me Craft QYZ CN keys mismatch: {sorted(lmc_present)}")

gate = QOL / "evidence" / "AI_GEAR_UP_KUBEK_COMPAT_GATE_V1.md"
if not gate.exists():
    errors.append("AI Gear Up Kubek compatibility gate evidence missing")

decisions = list(csv.DictReader((QOL / "QOL_DECISIONS_V1.csv").open(encoding="utf-8")))
by_id = {r["WorkshopId"]: r for r in decisions}
for required in ["2811300302","3231293294",FIXED,ORIGINAL,"3715230190",IQI,QUICKINV,"3157899228",SORT_CONTAINER,ALL_JOBS_OLD,ALL_JOBS_LUA,MORE_ORDERS,JANITOR,IO_STORAGE,"2652506080","3732248096",FSD,QUICK_SWAP,RICHER_MERCHANT,ORDER_TO_REST,REPAIR_KEY,MEDICAL_ICONS,"2920200449","3651612324",GAIN_XP_JOB,MORE_XP,EXTRAXP,LEVEL_CATCHUP,GRID_INV,ADV_INV,BETTER_MERGE,REPAIR_MARKERS,"3476781710",UNCONSCIOUS_HB,SIMPLE_PLANTS,NO_ROLE_V2,SUIT_LIGHT,EMO,SLOTS12,NT_GUIDE,PRESS_R_GE,MISSING_NO,NO_DEBUG_CONSOLE,DONT_CRASH,NETWORK_TWEAKS,DISCONNECT_GUARD]:
    if required not in by_id:
        errors.append(f"decision ledger missing {required}")

if by_id.get(ORIGINAL, {}).get("Decision") != "HOLD_INCOMPATIBLE":
    errors.append("original ConditionBars must remain HOLD_INCOMPATIBLE")
if not by_id.get(FIXED, {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("fixed ConditionBars must remain isolated before runtime promotion")
if not by_id.get("3715230190", {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("Crew Health Display must remain isolated before runtime promotion")
if not by_id.get(SORT_CONTAINER, {}).get("Decision", "").startswith("HOLD"):
    errors.append("Sort Container UI must remain HOLD")
if not by_id.get(ALL_JOBS_OLD, {}).get("Decision", "").startswith("HOLD"):
    errors.append("old XML All Jobs See Reports must remain HOLD")
if not by_id.get(ALL_JOBS_LUA, {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("Lua All Jobs should remain client-gated before MAIN promotion")
if not by_id.get(QUICK_SWAP, {}).get("Decision", "").startswith("HOLD"):
    errors.append("Quick Swap Hand~Bag must remain HOLD under current LeftAlt plan")
if not by_id.get(RICHER_MERCHANT, {}).get("Decision", "").startswith("HOLD"):
    errors.append("Richer Merchant must remain HOLD under QOL route ownership")
if not by_id.get(JANITOR, {}).get("Decision", "").startswith("HOLD"):
    errors.append("JanitorPlus must remain HOLD")
if not by_id.get(IO_STORAGE, {}).get("Decision", "").startswith("HOLD_DEFAULT_OPTIONAL_MAJOR_SERVER_PROFILE"):
    errors.append("IO Storage must remain default-HOLD/major-profile-only")
for held in (GAIN_XP_JOB, MORE_XP, EXTRAXP, GRID_INV, BETTER_MERGE, UNCONSCIOUS_HB):
    if not by_id.get(held, {}).get("Decision", "").startswith("HOLD"):
        errors.append(f"Wave5 held candidate {held} must remain HOLD")
if not by_id.get(LEVEL_CATCHUP, {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("Level Catchup Crew must remain isolated before promotion")
if not by_id.get(REPAIR_MARKERS, {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("Extra Info Repair Markers must remain isolated before promotion")
if not by_id.get(SIMPLE_PLANTS, {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("Simple Scannable Plants must remain isolated before promotion")
for held in (NO_ROLE_V2, SUIT_LIGHT, SLOTS12):
    if not by_id.get(held, {}).get("Decision", "").startswith("HOLD"):
        errors.append(f"Wave8 override-heavy candidate {held} must remain HOLD")
if not by_id.get(EMO, {}).get("Decision", "").startswith("OPTIONAL_MAJOR"):
    errors.append("Enhanced Medical Operation must remain major-profile-only")
if not by_id.get(NT_GUIDE, {}).get("Decision", "").startswith("OPTIONAL_WITH_NTCS"):
    errors.append("NT Guide must remain NTCS-only while CN is partial")
if not by_id.get(MISSING_NO, {}).get("Decision", "").startswith("OPTIONAL_TEST_STABILITY"):
    errors.append("Missing No must remain client/runtime-gated before promotion")
if not by_id.get(NO_DEBUG_CONSOLE, {}).get("Decision", "").startswith("OPTIONAL_TEST_NEAR_MAIN"):
    errors.append("No Debug Console must remain client-gated before MAIN promotion")
if not by_id.get(DONT_CRASH, {}).get("Decision", "").startswith("HOLD"):
    errors.append("Don't Crash must remain HOLD under the default QOL policy")
if not by_id.get(NETWORK_TWEAKS, {}).get("Decision", "").startswith("HOLD"):
    errors.append("NetworkTweaks must remain HOLD under the default QOL policy")
if not by_id.get(DISCONNECT_GUARD, {}).get("Decision", "").startswith("OPTIONAL_MP"):
    errors.append("Disconnect guard must remain an explicit multiplayer semantics option")

if errors:
    raise SystemExit("\n".join(errors))
print(f"QOL route static validation PASS: {len(PROFILES)} profiles, {len(decisions)} decisions; ConditionBars CN 4/4; More Orders CN 32/32; Medical Icons CN 37/37; Kubek CN 309/309; Missing No CN warning literals 9/9; Character Customizer CN UI literals 17/17; Wave8 override/profile isolation OK")
