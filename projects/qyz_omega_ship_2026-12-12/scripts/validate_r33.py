#!/usr/bin/env python3
import gzip, hashlib, json, pathlib, sys, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SUB = BASE / "runtime" / "QYZ_OMEGA_R33_RUNTIME" / "QYZ-OMEGA_RUNTIME_R33.sub"
OUT = BASE / "evidence" / "cloud" / "latest" / "STATIC_RESULT.json"
EXPECTED_SHA256 = "89a0a6eea98477851ce1299d388d71ce2ee9693757cd3636847d7410537741f3"

def fail(checks, name, detail):
    checks.append({"check": name, "pass": False, "detail": detail})

def ok(checks, name, detail):
    checks.append({"check": name, "pass": True, "detail": detail})

raw = SUB.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
root = ET.fromstring(gzip.decompress(raw))
checks = []

(ok if sha == EXPECTED_SHA256 else fail)(checks, "sha256", sha)
(ok if root.attrib.get("gameversion") == "1.15.38.1" else fail)(
    checks, "gameversion", root.attrib.get("gameversion"))
(ok if root.attrib.get("requiredcontentpackages") == "Vanilla, Home & Harbor Expansion" else fail)(
    checks, "required_content", root.attrib.get("requiredcontentpackages"))
(ok if "R33 RUNTIME" in root.attrib.get("name", "") else fail)(
    checks, "runtime_name", root.attrib.get("name"))

items = [e for e in root if e.tag == "Item"]
hulls = [e for e in root if e.tag == "Hull"]
gaps = [e for e in root if e.tag == "Gap"]

stabs = [e for e in items if e.attrib.get("identifier") == "singularityreactorstabilizer1"]
stab_flows = []
for s in stabs:
    p = next((c for c in s if c.tag == "Pump"), None)
    stab_flows.append(p.attrib.get("MaxFlow") if p is not None else None)
(ok if len(stabs) == 3 and stab_flows == ["50","50","50"] else fail)(
    checks, "singularity_stabilizers", {"count": len(stabs), "maxflows": stab_flows})

coolant = next((h for h in hulls if h.attrib.get("ID") == "452"), None)
(ok if coolant is not None and coolant.attrib.get("water") == "37632" else fail)(
    checks, "coolant_initial_water", None if coolant is None else coolant.attrib.get("water"))

makeup = next((e for e in items if e.attrib.get("ID") == "463"), None)
makeup_pump = next((c for c in makeup if c.tag == "Pump"), None) if makeup is not None else None
(ok if makeup_pump is not None and makeup_pump.attrib.get("MaxFlow") == "240" else fail)(
    checks, "coolant_makeup_flow", None if makeup_pump is None else makeup_pump.attrib.get("MaxFlow"))

shaft_motion = []
for e in items:
    if e.attrib.get("identifier") != "motiondetector":
        continue
    ms = next((c for c in e if c.tag == "MotionSensor"), None)
    if ms is not None and ms.attrib.get("RangeX") == "200" and ms.attrib.get("RangeY") == "320":
        shaft_motion.append((e.attrib.get("ID"), ms.attrib.get("UpdateInterval"), ms.attrib.get("DetectOffset")))
(ok if len(shaft_motion) == 12 and all(x[1] == "0.05" and x[2] == "0,0" for x in shaft_motion) else fail)(
    checks, "shaft_proximity_sensors", shaft_motion)

ladders = [e for e in items if e.attrib.get("identifier") == "dlcladder"]
tall = []
for e in ladders:
    rect = e.attrib.get("rect","").split(",")
    if len(rect)==4:
        try:
            if abs(float(rect[3])) >= 1200:
                tall.append(e.attrib.get("ID"))
        except ValueError:
            pass
(ok if len(tall) >= 3 else fail)(checks, "continuous_main_ladders", tall)

gap1141 = next((g for g in gaps if g.attrib.get("ID") == "1141"), None)
(ok if gap1141 is not None else fail)(checks, "dav_coolant_connectivity_gap_1141_present", None if gap1141 is None else gap1141.attrib)

result = {
    "artifact": str(SUB.relative_to(BASE)).replace("\\","/"),
    "sha256": sha,
    "gameversion": root.attrib.get("gameversion"),
    "name": root.attrib.get("name"),
    "checks": checks,
}
result["pass"] = all(x["pass"] for x in checks)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
raise SystemExit(0 if result["pass"] else 2)
