#!/usr/bin/env python3
import collections, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SUB = BASE / "runtime" / "QYZ_OMEGA_R38_RUNTIME" / "QYZ-OMEGA_RUNTIME_R38.sub"
EVIDENCE = BASE / "evidence" / "cloud" / "latest" / "R38_RELEASE_STATIC_RESULT.json"
EXPECTED = "b606ad7c9c0eed70e36faefe9e407c3a6e40f1da672869e981f664a15141c28d"

raw = SUB.read_bytes()
root = ET.fromstring(gzip.decompress(raw))
items = {e.attrib.get("ID"): e for e in root if e.tag == "Item" and e.attrib.get("ID")}
ids = [e.attrib.get("ID") for e in root if e.attrib.get("ID")]

refs = collections.defaultdict(list)
for iid, it in items.items():
    cp = it.find("ConnectionPanel")
    if cp is None:
        continue
    for c in cp:
        for l in c.findall("link"):
            refs[l.attrib["w"]].append((iid, c.tag, c.attrib.get("name"), l.attrib.get("i")))

def endpoint_items(wid):
    return {x[0] for x in refs.get(wid, [])}

def links(iid, direction, name):
    cp = items[iid].find("ConnectionPanel")
    out = []
    for c in cp:
        if c.tag == direction and c.attrib.get("name") == name:
            out.extend(l.attrib.get("w") for l in c.findall("link"))
    return out

checks = {
    "sha256": hashlib.sha256(raw).hexdigest() == EXPECTED,
    "name": root.attrib.get("name") == "乾元·极 [R38 RUNTIME]",
    "unique_direct_entity_ids": len(ids) == len(set(ids)),
    "all_referenced_wires_two_ended": all(len(v) == 2 for v in refs.values()),
    "r37_engine_wire60": endpoint_items("60") == {"1646", "183"},
    "r34_coolant_wire874": endpoint_items("874") == {"1463", "463"},
    "r34_stab_wire2256": endpoint_items("2256") == {"1465", "1447"},
    "r34_stab_wire2257": endpoint_items("2257") == {"1466", "1448"},
    "r34_stab_wire2258": endpoint_items("2258") == {"1467", "1449"},
}

or_ids = {"2325","2329","2333","2337","2341","2345","2349","2353","2357","2361","2365","2369"}
checks["r36_all_12_or_outputs_one"] = all(
    (lambda c: c is not None and c.attrib.get("Output") == "1")
    (next((c for c in items[i] if c.tag.lower().endswith("orcomponent")), None))
    for i in or_ids
)

expected = {
    "D2_Z2": ("2389","2390","2391","2392","2385","power_out_0"),
    "D2_Z3": ("2393","2394","2395","2396","2385","power_out_1"),
    "D2_Z5": ("2397","2398","2399","2400","2385","power_out_2"),
    "D3_Z2": ("2401","2402","2403","2404","2385","power_out_3"),
    "D3_Z3": ("2405","2406","2407","2408","2385","power_out_4"),
    "D3_Z5": ("2409","2410","2411","2412","2387","power_out_0"),
    "D4_Z1": ("2413","2414","2415","2416","2387","power_out_1"),
    "D4_Z3": ("2417","2418","2419","2420","2387","power_out_2"),
    "D4_Z5": ("2421","2422","2423","2424","2387","power_out_3"),
}
for label,(det,pump,sig,pwr,dist,outname) in expected.items():
    d, p = items.get(det), items.get(pump)
    checks[f"{label}_entities"] = d is not None and p is not None and         d.attrib.get("name") == f"QYZ R38 EMERGENCY WATER DETECTOR {label}" and         p.attrib.get("name") == f"QYZ R38 EMERGENCY DRAIN PUMP {label}"
    pc = p.find("Pump") if p is not None else None
    checks[f"{label}_pump_spec"] = pc is not None and pc.attrib.get("MaxFlow") == "120" and pc.attrib.get("FlowPercentage") == "-100"
    checks[f"{label}_signal_wire"] = endpoint_items(sig) == {det, pump}
    checks[f"{label}_power_wire"] = endpoint_items(pwr) == {dist, pump}
    checks[f"{label}_dist_output"] = pwr in links(dist, "output", outname)

checks["dist2385_feed"] = endpoint_items("2386") == {"2116","2385"} and "2386" in links("2116","output","power_out_3")
checks["dist2387_feed"] = endpoint_items("2388") == {"2116","2387"} and "2388" in links("2116","output","power_out_4")

result = {"candidate":"R38","sha256":hashlib.sha256(raw).hexdigest(),"checks":checks,"pass":all(checks.values())}
EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
EVIDENCE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=True, indent=2))
raise SystemExit(0 if result["pass"] else 2)
