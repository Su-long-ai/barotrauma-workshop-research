#!/usr/bin/env python3
import gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SUB = BASE / "runtime" / "QYZ_OMEGA_R36_RUNTIME" / "QYZ-OMEGA_RUNTIME_R36.sub"
EVIDENCE = BASE / "evidence" / "cloud" / "latest" / "R36_RELEASE_STATIC_RESULT.json"
EXPECTED_SHA = "47bc213c7c203a672816b237ba7dc50a3dd178d576f476acc4296cc46e945294"
OR_IDS = {"2325","2329","2333","2337","2341","2345","2349","2353","2357","2361","2365","2369"}
HATCH_IDS = {"1382","1383","1384","1385","1391","1392","1393","1394","1400","1401","1402","1403"}
LADDERS = {"1377":"1437,600,14,1200","1386":"2717,600,14,1200","1395":"3997,600,14,1200"}
EXPECTED_SEGMENTS = {
    384: [(744,636),(1508,1152),(2788,1152),(4068,636)],
    128: [(744,636),(1508,1152),(2788,1152),(4068,636)],
    -128: [(744,636),(1508,1152),(2788,1152),(4068,636)],
    -384: [(744,636),(1508,1152),(2788,1152),(4068,636)],
}
OPENINGS = [(1380,1508),(2660,2788),(3940,4068)]

raw = SUB.read_bytes()
root = ET.fromstring(gzip.decompress(raw))
checks = {}
checks["sha256"] = hashlib.sha256(raw).hexdigest() == EXPECTED_SHA
checks["name"] = root.attrib.get("name") == "乾元·极 [R36 RUNTIME]"

top_ids = [e.attrib["ID"] for e in list(root) if e.attrib.get("ID")]
checks["top_level_ids_unique"] = len(top_ids) == len(set(top_ids))

or_values = {}
for item in root.iter("Item"):
    iid = item.attrib.get("ID")
    if iid not in OR_IDS:
        continue
    comp = next((c for c in item if c.tag.lower().endswith("orcomponent")), None)
    or_values[iid] = None if comp is None else comp.attrib.get("Output")
checks["all_12_or_outputs_one"] = len(or_values) == 12 and all(v == "1" for v in or_values.values())

floor_segments = {}
no_overlap = True
for y in EXPECTED_SEGMENTS:
    segs = []
    for e in root.iter("Structure"):
        if e.attrib.get("identifier") != "dlchorizontalinsidewall2":
            continue
        x,ey,w,h = [int(float(v)) for v in e.attrib["rect"].split(",")]
        if ey == y and x in {744,1508,2788,4068} and h == 48:
            segs.append((x,w))
            for a,b in OPENINGS:
                if max(x,a) < min(x+w,b):
                    no_overlap = False
    floor_segments[str(y)] = sorted(segs)
    checks[f"deck_{y}_segments_exact"] = sorted(segs) == EXPECTED_SEGMENTS[y]
checks["no_solid_deck_overlap_at_12_hatches"] = no_overlap

items = {e.attrib.get("ID"): e for e in root.iter("Item") if e.attrib.get("ID")}
checks["all_12_hatches_present"] = HATCH_IDS.issubset(items)
checks["main_ladders_unchanged"] = all(items.get(i) is not None and items[i].attrib.get("rect") == rect for i,rect in LADDERS.items())

result = {
    "candidate": "R36",
    "sha256": hashlib.sha256(raw).hexdigest(),
    "checks": checks,
    "or_outputs": or_values,
    "floor_segments": floor_segments,
    "pass": all(checks.values()),
}
EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
EVIDENCE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=True, indent=2))
raise SystemExit(0 if result["pass"] else 2)
