#!/usr/bin/env python3
import gzip
import hashlib
import json
import pathlib
import xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SUB = BASE / "runtime" / "QYZ_OMEGA_R34_RUNTIME" / "QYZ-OMEGA_RUNTIME_R34.sub"
if not SUB.exists():
    raise SystemExit("R34 artifact missing")

root = ET.fromstring(gzip.open(SUB, "rb").read())
items = {e.attrib.get("ID"): e for e in root.iter("Item") if e.attrib.get("ID")}

def endpoints(wid):
    out = []
    for item in root.iter("Item"):
        cp = item.find("ConnectionPanel")
        if cp is None:
            continue
        for c in cp:
            for l in c.findall("link"):
                if l.attrib.get("w") == wid:
                    out.append({
                        "item": item.attrib.get("ID"),
                        "identifier": item.attrib.get("identifier"),
                        "kind": c.tag,
                        "connection": c.attrib.get("name"),
                        "index": l.attrib.get("i"),
                    })
    return sorted(out, key=lambda x: (x["index"] or "", x["item"] or ""))

expected = {
    "874": {"source": "1463", "target": "463"},
    "2256": {"source": "1465", "target": "1447"},
    "2257": {"source": "1466", "target": "1448"},
    "2258": {"source": "1467", "target": "1449"},
}
wire_checks = {}
for wid, exp in expected.items():
    eps = endpoints(wid)
    src = [e for e in eps if e["index"] == "0"]
    dst = [e for e in eps if e["index"] == "1"]
    ok = (
        len(eps) == 2 and len(src) == 1 and len(dst) == 1
        and src[0]["item"] == exp["source"] and src[0]["connection"] == "power_out"
        and dst[0]["item"] == exp["target"] and dst[0]["connection"] == "power_in"
    )
    wire_checks[wid] = {"ok": ok, "endpoints": eps}

storage = {}
for sid in ("1463", "1465", "1466", "1467"):
    item = items[sid]
    pc = item.find("PowerContainer")
    if pc is None:
        raise SystemExit(f"storage {sid} lacks PowerContainer")
    charge = float(pc.attrib.get("Charge", "0"))
    capacity = float(pc.attrib.get("Capacity", "0"))
    max_output = float(pc.attrib.get("MaxOutPut", "0"))
    storage[sid] = {
        "charge": charge,
        "capacity": capacity,
        "max_output": max_output,
        "ok": charge > 0 and capacity > 0 and max_output >= 1000,
    }

pump = items["463"].find("Pump")
coolant_ok = pump is not None and float(pump.attrib.get("MaxFlow", "0")) == 240.0
name_ok = root.attrib.get("name") == "乾元·极 [R34 RUNTIME]"

result = {
    "pass": name_ok and coolant_ok and all(v["ok"] for v in wire_checks.values()) and all(v["ok"] for v in storage.values()),
    "name": root.attrib.get("name"),
    "sha256": hashlib.sha256(SUB.read_bytes()).hexdigest(),
    "coolant_makeup_maxflow": float(pump.attrib.get("MaxFlow", "0")) if pump is not None else None,
    "wire_checks": wire_checks,
    "startup_storage": storage,
}
evidence = BASE / "evidence" / "cloud" / "latest"
evidence.mkdir(parents=True, exist_ok=True)
(evidence / "R34_STARTUP_STATIC_RESULT.json").write_text(json.dumps(result, ensure_ascii=True, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=True, indent=2))
raise SystemExit(0 if result["pass"] else 2)
