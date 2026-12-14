#!/usr/bin/env python3
import copy, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
A = BASE / "runtime" / "QYZ_OMEGA_R40_RUNTIME" / "QYZ-OMEGA_RUNTIME_R40.sub"
B = BASE / "runtime" / "QYZ_OMEGA_R41_RUNTIME" / "QYZ-OMEGA_RUNTIME_R41.sub"
E = BASE / "evidence" / "cloud" / "latest" / "R41_RELEASE_STATIC_RESULT.json"
EXPECTED = "135519312fc1873c89262280fe0ffb37d39ee3d1fe171d713c3889b3ba2593d1"

D1 = {
    "D1_Z1": ("1207", "2301", "2302"),
    "D1_Z2": ("1209", "2305", "2306"),
    "D1_Z3": ("1211", "2309", "2310"),
    "D1_Z4": ("1213", "2313", "2314"),
    "D1_Z5": ("1215", "2317", "2318"),
}
ALLOWED_CHANGED_EXISTING = {"2116"} | {v[1] for v in D1.values()}

def load(p):
    return ET.fromstring(gzip.decompress(p.read_bytes()))

def norm(e):
    return (e.tag, tuple(sorted(e.attrib.items())), tuple(norm(c) for c in e))

def conn(e, tag, name):
    cp = e.find("ConnectionPanel")
    if cp is None:
        return None
    for c in cp:
        if c.tag == tag and c.get("name") == name:
            return c
    return None

def links(e, tag, name):
    c = conn(e, tag, name)
    if c is None:
        return []
    return [(l.get("w"), l.get("i")) for l in c.findall("link")]

def strip_new_links(e, new_ids):
    x = copy.deepcopy(e)
    cp = x.find("ConnectionPanel")
    if cp is not None:
        for c in cp:
            for l in list(c.findall("link")):
                if l.get("w") in new_ids:
                    c.remove(l)
    return x

def rect_center(e):
    x, y, w, h = [float(v) for v in e.get("rect").split(",")]
    return x + w / 2.0, y - h / 2.0

def hull_contains(h, point):
    x, y, w, hh = [float(v) for v in (h.get("rect") or h.get("Rect")).split(",")]
    px, py = point
    return x <= px <= x + w and y - hh <= py <= y

a, b = load(A), load(B)
ai = {e.get("ID"): e for e in a if e.tag == "Item" and e.get("ID")}
bi = {e.get("ID"): e for e in b if e.tag == "Item" and e.get("ID")}
new_ids = set(bi) - set(ai)
removed_ids = set(ai) - set(bi)

checks = {}
checks["sha256"] = hashlib.sha256(B.read_bytes()).hexdigest() == EXPECTED
checks["name"] = b.get("name") == "\u4e7e\u5143\u00b7\u6781 [R41 RUNTIME]"
all_ids = [e.get("ID") for e in b if e.get("ID")]
checks["unique_direct_entity_ids"] = len(all_ids) == len(set(all_ids))
checks["no_removed_base_items"] = not removed_ids
checks["exactly_34_new_items"] = len(new_ids) == 34

unexpected_existing = []
changed_existing = []
for iid, old in ai.items():
    new = bi[iid]
    if norm(old) != norm(new):
        changed_existing.append(iid)
        if iid not in ALLOWED_CHANGED_EXISTING:
            unexpected_existing.append(iid)
            continue
        if norm(old) != norm(strip_new_links(new, new_ids)):
            unexpected_existing.append(iid)

checks["only_expected_existing_link_additions"] = not unexpected_existing
checks["changed_existing_exact_set"] = set(changed_existing) == ALLOWED_CHANGED_EXISTING

new_pumps = [e for iid, e in bi.items() if iid in new_ids and (e.get("name") or "").startswith("QYZ R41 EXTRA DRAIN PUMP ")]
new_dists = [e for iid, e in bi.items() if iid in new_ids and (e.get("name") or "").startswith("QYZ R41 D1 EXTRA DRAIN DISTRIBUTOR ")]
new_wires = [e for iid, e in bi.items() if iid in new_ids and e.find("Wire") is not None]

checks["ten_new_original_flow_pumps"] = (
    len(new_pumps) == 10
    and all(e.get("identifier") == "descendantsmallpump" for e in new_pumps)
    and all(e.find("Pump") is not None and e.find("Pump").get("MaxFlow") == "120" for e in new_pumps)
    and all(e.find("Pump").get("PowerConsumption") == "100" for e in new_pumps)
)
checks["two_new_independent_distributors"] = (
    len(new_dists) == 2 and all(e.get("identifier") == "powerdistributor" for e in new_dists)
)
checks["twenty_two_new_wires"] = len(new_wires) == 22

dist_by_name = {e.get("name"): e for e in new_dists}
dist_a = dist_by_name.get("QYZ R41 D1 EXTRA DRAIN DISTRIBUTOR A")
dist_b = dist_by_name.get("QYZ R41 D1 EXTRA DRAIN DISTRIBUTOR B")
fast = bi["2116"]
out5 = links(fast, "output", "power_out_5")
out6 = links(fast, "output", "power_out_6")
out7 = links(fast, "output", "power_out_7")
checks["fast_spares_5_6_used_7_preserved"] = (
    len(out5) == 1 and out5[0][0] in new_ids
    and len(out6) == 1 and out6[0][0] in new_ids
    and len(out7) == 0
)

# Both distributors must have one new power input and exactly five populated outputs.
def dist_ok(d):
    if d is None:
        return False
    pin = links(d, "input", "power_in")
    outs = [links(d, "output", f"power_out_{i}") for i in range(5)]
    extra = [links(d, "output", f"power_out_{i}") for i in range(5, 8)]
    return len(pin) == 1 and pin[0][0] in new_ids and all(len(x) == 1 and x[0][0] in new_ids for x in outs) and all(len(x) == 0 for x in extra)

checks["distributor_a_five_outputs"] = dist_ok(dist_a)
checks["distributor_b_five_outputs"] = dist_ok(dist_b)

hulls = {}
for e in b.iter():
    if e.tag.lower() == "hull":
        iid = e.get("ID") or e.get("id")
        if iid:
            hulls[iid] = e

zone_report = []
zone_ok = True
for zi, (label, (hid, detector_id, original_pump_id)) in enumerate(D1.items()):
    detector = bi[detector_id]
    original = bi[original_pump_id]
    extra = [p for p in new_pumps if (p.get("name") or "").startswith(f"QYZ R41 EXTRA DRAIN PUMP {label} ")]
    sig_new = [w for w, _ in links(detector, "output", "signal_out") if w in new_ids]

    this_ok = len(extra) == 2 and len(sig_new) == 2
    pump_rows = []
    for p in sorted(extra, key=lambda e: int(e.get("ID"))):
        pin = links(p, "input", "power_in")
        sin = links(p, "input", "set_active")
        center = rect_center(p)
        in_hull = hull_contains(hulls[hid], center)
        this_ok = this_ok and len(pin) == 1 and pin[0][0] in new_ids and len(sin) == 1 and sin[0][0] in new_ids and in_hull
        pump_rows.append({
            "id": p.get("ID"),
            "rect": p.get("rect"),
            "center": center,
            "in_expected_hull": in_hull,
            "power_wire": pin[0][0] if pin else None,
            "signal_wire": sin[0][0] if sin else None,
            "maxflow": p.find("Pump").get("MaxFlow") if p.find("Pump") is not None else None,
        })

    # Original pump must remain byte-for-byte equivalent to R40.
    original_unchanged = norm(ai[original_pump_id]) == norm(original)
    this_ok = this_ok and original_unchanged
    zone_ok = zone_ok and this_ok
    zone_report.append({
        "zone": label,
        "hull": hid,
        "detector": detector_id,
        "original_pump": original_pump_id,
        "new_signal_links": sig_new,
        "extra_pumps": pump_rows,
        "total_pumps_after": 1 + len(extra),
        "ok": this_ok,
    })

checks["five_d1_zones_each_total_three_pumps"] = zone_ok
checks["r41_note_present"] = "R41: add two independent original-flow emergency drain pumps" in (b.get("description") or "")

result = {
    "candidate": "R41",
    "sha256": hashlib.sha256(B.read_bytes()).hexdigest(),
    "new_item_count": len(new_ids),
    "changed_existing": sorted(changed_existing, key=int),
    "unexpected_existing": sorted(unexpected_existing, key=int),
    "fast_out5": out5,
    "fast_out6": out6,
    "fast_out7": out7,
    "zones": zone_report,
    "checks": checks,
    "pass": all(checks.values()),
}
E.parent.mkdir(parents=True, exist_ok=True)
E.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=True, indent=2))
raise SystemExit(0 if result["pass"] else 2)
