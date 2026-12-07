from pathlib import Path
import csv
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
QOL = ROOT / "projects/latest_unrestricted_cn_2026-12-07/qol"
PROFILES = sorted((QOL / "profiles").glob("*.xml"))

FIXED = "3847124130"
ORIGINAL = "3471496395"
IQI = "3702794488"
LUACS = "2559634234"
BASE_REQUIRED = {
    "3848036735", "3621263586", "3623124595", "2811300302",
    "3783463427", "2518816103", "3218219821", "2772926011",
    "2389600483", "2544952900", "2764968387", "2852411866", LUACS,
}
errors = []

for path in PROFILES:
    root = ET.parse(path).getroot()
    ids = [n.attrib["id"] for n in root if n.tag == "Workshop"]
    if len(ids) != len(set(ids)):
        errors.append(f"{path.name}: duplicate Workshop IDs")
    missing = sorted(BASE_REQUIRED - set(ids))
    if missing:
        errors.append(f"{path.name}: lost V4 baseline IDs {missing}")
    if ORIGINAL in ids:
        errors.append(f"{path.name}: forbidden original ConditionBars {ORIGINAL}")
    if FIXED in ids and ORIGINAL in ids:
        errors.append(f"{path.name}: original+fixed ConditionBars coexist")
    if IQI in ids:
        errors.append(f"{path.name}: IQI {IQI} is forbidden by V4 C# isolation")
    if (FIXED in ids or "3715230190" in ids or "3231293294" in ids) and LUACS not in ids:
        errors.append(f"{path.name}: LuaCs missing")
    if ids.count(LUACS) != 1:
        errors.append(f"{path.name}: LuaCs must appear exactly once")

decisions = list(csv.DictReader((QOL / "QOL_DECISIONS_V1.csv").open(encoding="utf-8")))
by_id = {r["WorkshopId"]: r for r in decisions}
for required in ["2811300302","3231293294",FIXED,ORIGINAL,"3715230190",IQI]:
    if required not in by_id:
        errors.append(f"decision ledger missing {required}")

if by_id.get(ORIGINAL, {}).get("Decision") != "HOLD_INCOMPATIBLE":
    errors.append("original ConditionBars must remain HOLD_INCOMPATIBLE")
if not by_id.get(FIXED, {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("fixed ConditionBars must remain isolated before runtime promotion")
if not by_id.get("3715230190", {}).get("Decision", "").startswith("OPTIONAL_TEST"):
    errors.append("Crew Health Display must remain isolated before runtime promotion")

if errors:
    raise SystemExit("\n".join(errors))
print(f"QOL route static validation PASS: {len(PROFILES)} profiles, {len(decisions)} decisions")
