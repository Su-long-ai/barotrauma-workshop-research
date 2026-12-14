#!/usr/bin/env python3
import gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SUB = BASE / "runtime" / "QYZ_OMEGA_R37_RUNTIME" / "QYZ-OMEGA_RUNTIME_R37.sub"
EVIDENCE = BASE / "evidence" / "cloud" / "latest" / "R37_RELEASE_STATIC_RESULT.json"
EXPECTED_SHA = "3e26de6b9930edb80a6dadb85bc70e5d91cddbb234e5c1f740c73d8c3b427584"

raw = SUB.read_bytes()
root = ET.fromstring(gzip.decompress(raw))
items = {e.attrib.get("ID"): e for e in root.iter("Item") if e.attrib.get("ID")}

def links(item_id, direction, name):
    cp=items[item_id].find("ConnectionPanel")
    out=[]
    for conn in cp:
        if conn.tag==direction and conn.attrib.get("name")==name:
            out.extend(l.attrib.get("w") for l in conn.findall("link"))
    return out

checks = {
    "sha256": hashlib.sha256(raw).hexdigest() == EXPECTED_SHA,
    "name": root.attrib.get("name") == "乾元·极 [R37 RUNTIME]",
    "engine183_power_in_has_wire60": "60" in links("183","input","power_in"),
    "legacy_distributor425_no_wire60": "60" not in links("425","output","power_out_4"),
    "main_engine_bus1646_has_wire60": "60" in links("1646","output","power"),
}
# Preserve the two R36 cross-deck fixes.
or_ids={"2325","2329","2333","2337","2341","2345","2349","2353","2357","2361","2365","2369"}
or_values={}
for iid in or_ids:
    comp=next((c for c in items[iid] if c.tag.lower().endswith("orcomponent")),None)
    or_values[iid]=None if comp is None else comp.attrib.get("Output")
checks["r36_all_12_or_outputs_one"] = len(or_values)==12 and all(v=="1" for v in or_values.values())
openings=[(1380,1508),(2660,2788),(3940,4068)]
no_overlap=True
for y in (384,128,-128,-384):
    for e in root.iter("Structure"):
        if e.attrib.get("identifier")!="dlchorizontalinsidewall2": continue
        x,ey,w,h=[int(float(v)) for v in e.attrib["rect"].split(",")]
        if ey!=y or h!=48: continue
        for a,b in openings:
            if max(x,a)<min(x+w,b):
                no_overlap=False
checks["r36_no_solid_deck_overlap_at_12_hatches"]=no_overlap

result={"candidate":"R37","sha256":hashlib.sha256(raw).hexdigest(),"checks":checks,"pass":all(checks.values())}
EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
EVIDENCE.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=True,indent=2))
raise SystemExit(0 if result["pass"] else 2)
