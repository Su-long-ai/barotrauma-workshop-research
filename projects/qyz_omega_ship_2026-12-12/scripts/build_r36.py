#!/usr/bin/env python3
import copy, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R34_RUNTIME" / "QYZ-OMEGA_RUNTIME_R34.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R36_RUNTIME"
OUT = OUTDIR / "QYZ-OMEGA_RUNTIME_R36.sub"
EXPECTED = "47bc213c7c203a672816b237ba7dc50a3dd178d576f476acc4296cc46e945294"

OUTDIR.mkdir(parents=True, exist_ok=True)
root = ET.fromstring(gzip.open(SRC, "rb").read())
root.set("name", "乾元·极 [R36 RUNTIME]")
note = "R36: split four solid deck structures around all 12 main-shaft hatch openings."
desc = root.attrib.get("description", "")
if note not in desc:
    root.set("description", (desc + " | " + note).strip(" |"))

# Fold the proven R35 hatch-control correction into R36.
or_ids = {"2325","2329","2333","2337","2341","2345","2349","2353","2357","2361","2365","2369"}
seen = set()
for item in root.iter("Item"):
    iid = item.attrib.get("ID")
    if iid not in or_ids:
        continue
    for comp in item:
        if comp.tag.lower().endswith("orcomponent"):
            comp.set("Output", "1")
            seen.add(iid)
            break
if seen != or_ids:
    raise RuntimeError(f"missing OR components: {sorted(or_ids-seen)}")

# Replace each 3960 px solid deck with four solid segments, leaving three
# exact 128 px hatch apertures at x=1380..1508, 2660..2788, 3940..4068.
segments = [(744,636),(1508,1152),(2788,1152),(4068,636)]
floor_ids = ["1228","1239","1250","1261"]
used = {int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID","").isdigit()}
nextid = max(used) + 1
changes = []
for fid in floor_ids:
    parent = idx = floor = None
    for par in root.iter():
        for i, ch in enumerate(list(par)):
            if ch.tag == "Structure" and ch.attrib.get("ID") == fid:
                parent, idx, floor = par, i, ch
                break
        if floor is not None:
            break
    if floor is None:
        raise RuntimeError("missing floor " + fid)
    x,y,w,h = [int(float(v)) for v in floor.attrib["rect"].split(",")]
    if (x,w,h) != (744,3960,48):
        raise RuntimeError((fid, floor.attrib["rect"]))
    floor.set("rect", f"{segments[0][0]},{y},{segments[0][1]},{h}")
    changes.append([fid, f"{x},{y},{w},{h}", floor.attrib["rect"]])
    insert_at = idx + 1
    for sx, sw in segments[1:]:
        while nextid in used:
            nextid += 1
        clone = copy.deepcopy(floor)
        clone.set("ID", str(nextid))
        clone.set("rect", f"{sx},{y},{sw},{h}")
        used.add(nextid)
        parent.insert(insert_at, clone)
        insert_at += 1
        changes.append([str(nextid), fid, clone.attrib["rect"]])
        nextid += 1

xml = ET.tostring(root, encoding="utf-8", xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
        gz.write(xml)

(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R36 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R36.sub" />\n'
    '</contentpackage>\n',
    encoding="utf-8",
)

sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
report = {"sha256": sha, "size": OUT.stat().st_size, "or_outputs_fixed": len(seen), "deck_changes": changes}
print(json.dumps(report, ensure_ascii=True, indent=2))
if sha != EXPECTED:
    raise SystemExit(f"R36 reproducibility failure: {sha} != {EXPECTED}")
