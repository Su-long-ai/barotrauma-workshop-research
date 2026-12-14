#!/usr/bin/env python3
import copy, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R37_RUNTIME" / "QYZ-OMEGA_RUNTIME_R37.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R38_RUNTIME"
OUT = OUTDIR / "QYZ-OMEGA_RUNTIME_R38.sub"
EXPECTED = "b606ad7c9c0eed70e36faefe9e407c3a6e40f1da672869e981f664a15141c28d"

root = ET.fromstring(gzip.decompress(SRC.read_bytes()))
root.set("name", "乾元·极 [R38 RUNTIME]")
note = "R38: add detector-controlled emergency drain pumps to all nine previously unpumped D2-D4 main compartments."
desc = root.attrib.get("description", "")
if note not in desc:
    root.set("description", (desc + " | " + note).strip(" |"))

items = {e.attrib.get("ID"): e for e in root if e.tag == "Item" and e.attrib.get("ID")}
used = {int(e.attrib["ID"]) for e in root if e.attrib.get("ID", "").isdigit()}
nextid = max(used) + 1

def new_id():
    global nextid
    while nextid in used:
        nextid += 1
    v = str(nextid)
    used.add(nextid)
    nextid += 1
    return v

def clone_item(srcid, newid, name, rect):
    e = copy.deepcopy(items[srcid])
    e.set("ID", newid)
    e.set("name", name)
    e.set("rect", rect)
    return e

def clear_links(e):
    cp = e.find("ConnectionPanel")
    if cp is None:
        return
    for c in cp:
        for l in list(c.findall("link")):
            c.remove(l)

def conn(e, tag, name):
    cp = e.find("ConnectionPanel")
    for c in cp:
        if c.tag == tag and c.attrib.get("name") == name:
            return c
    raise RuntimeError((e.attrib.get("ID"), tag, name))

def add_link(e, tag, name, wid, index):
    ET.SubElement(conn(e, tag, name), "link", {"w": wid, "i": str(index)})

def set_wire(e, nodes):
    w = e.find("Wire")
    if w is None:
        raise RuntimeError("wire component missing")
    w.set("nodes", nodes)

# Two independent hidden drain distributors, using unused outputs 3 and 4
# of the already-proven singularity-domain fast distributor 2116.
dists = []
for j, (x, outname) in enumerate([(3092, "power_out_3"), (3152, "power_out_4")], 1):
    did = new_id()
    dist = clone_item("2283", did, f"QYZ R38 INTERNAL DRAIN DISTRIBUTOR {j}", f"{x},-688,56,64")
    clear_links(dist)
    wid = new_id()
    wire = clone_item("2285", wid, "", f"{x},-712,42,16")
    clear_links(wire)
    dcx = x + 28
    set_wire(wire, f"3500;250;3500;-720;{dcx};-720")
    add_link(items["2116"], "output", outname, wid, 0)
    add_link(dist, "input", "power_in", wid, 1)
    root.append(dist)
    root.append(wire)
    dists.append((dist, dcx))

specs = [
    ("D2_Z2", "1220", 1911, 397, 1934, 159, 0, 0),
    ("D2_Z3", "1222", 2467, 397, 2490, 159, 0, 1),
    ("D2_Z5", "1226", 4291, 397, 4314, 159, 0, 2),
    ("D3_Z2", "1231", 1911, 142, 1934, -97, 0, 3),
    ("D3_Z3", "1233", 2467, 142, 2490, -97, 0, 4),
    ("D3_Z5", "1237", 4291, 142, 4314, -97, 1, 0),
    ("D4_Z1", "1240", 1111, -108, 1134, -353, 1, 1),
    ("D4_Z3", "1244", 2467, -108, 2490, -353, 1, 2),
    ("D4_Z5", "1248", 4291, -108, 4314, -353, 1, 3),
]
created = []
for label, hid, px, py, dx, dy, di, oi in specs:
    detector_id, pump_id, sig_id, pwr_id = new_id(), new_id(), new_id(), new_id()
    detector = clone_item("2022", detector_id, f"QYZ R38 EMERGENCY WATER DETECTOR {label}", f"{dx},{dy},20,18")
    pump = clone_item("2023", pump_id, f"QYZ R38 EMERGENCY DRAIN PUMP {label}", f"{px},{py},67,44")
    sig = clone_item("2026", sig_id, "", f"{dx-99},{py-22},42,16")
    pwr = clone_item("2285", pwr_id, "", f"{px},{py-22},42,16")
    for e in (detector, pump, sig, pwr):
        clear_links(e)
    detcx, detcy = dx + 10, dy - 9
    pumpcx, pumpcy = px + 33.5, py - 22
    set_wire(sig, f"{detcx};{detcy};{pumpcx};{pumpcy}")
    dist, dcx = dists[di]
    set_wire(pwr, f"{dcx};-720;{pumpcx};-720;{pumpcx};{pumpcy}")
    add_link(detector, "output", "signal_out", sig_id, 0)
    add_link(pump, "input", "set_active", sig_id, 1)
    add_link(dist, "output", f"power_out_{oi}", pwr_id, 0)
    add_link(pump, "input", "power_in", pwr_id, 1)
    root.extend([detector, pump, sig, pwr])
    created.append({"label": label, "hull": hid, "detector": detector_id, "pump": pump_id,
                    "signal_wire": sig_id, "power_wire": pwr_id, "dist": dist.attrib["ID"],
                    "dist_output": oi})

OUTDIR.mkdir(parents=True, exist_ok=True)
xml = ET.tostring(root, encoding="utf-8", xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
        gz.write(xml)

(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R38 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R38.sub" />\n'
    '</contentpackage>\n', encoding="utf-8")

sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
report = {"sha256": sha, "size": OUT.stat().st_size,
          "new_distributors": [d[0].attrib["ID"] for d in dists], "created": created}
print(json.dumps(report, ensure_ascii=True, indent=2))
if sha != EXPECTED:
    raise SystemExit(f"R38 reproducibility failure: {sha} != {EXPECTED}")
