from pathlib import Path
import csv
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "projects/latest_unrestricted_cn_2026-12-07"
QOL = BASE / "qol"
PROFILES = sorted((QOL / "profiles").glob("*.xml"))

FIXED = "3847124130"
ORIGINAL = "3471496395"
IQI = "3702794488"
LUACS = "2559634234"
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
JANITOR = "3622045010"
IO_STORAGE = "3646358075"
MORE_ORDERS = "3574799606"
MO_CN_NAME = "QYZ More Orders CN Delta 1.2.2"
MO_CN = BASE / "local_support" / "QYZ_More_Orders_CN_Delta_1.2.2"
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
    if IQI in ids:
        errors.append(f"{path.name}: IQI {IQI} is forbidden by V4 C# isolation")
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
    if JANITOR in ids:
        errors.append(f"{path.name}: held JanitorPlus must not enter active profiles")
    if IO_STORAGE in ids:
        errors.append(f"{path.name}: IO Storage is major-profile-only and must not enter default QOL profiles")
    if QUICKINV in ids and TMB in ids:
        errors.append(f"{path.name}: QuickInventoryKeys and toomanybaro share Inventory.UpdateSlot; no first-pass combined profile")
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

decisions = list(csv.DictReader((QOL / "QOL_DECISIONS_V1.csv").open(encoding="utf-8")))
by_id = {r["WorkshopId"]: r for r in decisions}
for required in ["2811300302","3231293294",FIXED,ORIGINAL,"3715230190",IQI,QUICKINV,"3157899228",SORT_CONTAINER,ALL_JOBS_OLD,ALL_JOBS_LUA,MORE_ORDERS,JANITOR,IO_STORAGE,"2652506080","3732248096",FSD,QUICK_SWAP,RICHER_MERCHANT,ORDER_TO_REST,REPAIR_KEY,"3748775860","2920200449"]:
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

if errors:
    raise SystemExit("\n".join(errors))
print(f"QOL route static validation PASS: {len(PROFILES)} profiles, {len(decisions)} decisions; ConditionBars CN 4/4; More Orders CN 32/32")
