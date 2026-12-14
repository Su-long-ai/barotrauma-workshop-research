#!/usr/bin/env python3
import copy, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R40_RUNTIME" / "QYZ-OMEGA_RUNTIME_R40.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R41_RUNTIME"
OUT = OUTDIR / "QYZ-OMEGA_RUNTIME_R41.sub"
EXPECTED = "135519312fc1873c89262280fe0ffb37d39ee3d1fe171d713c3889b3ba2593d1"

root = ET.fromstring(gzip.decompress(SRC.read_bytes()))
root.set("name", "\u4e7e\u5143\u00b7\u6781 [R41 RUNTIME]")
note = "R41: add two independent original-flow emergency drain pumps to each D1 Z1-Z5 compartment, raising each from one to three pumps without changing prefab values."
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

def clone_item(srcid, newid, name=None, rect=None):
    e = copy.deepcopy(items[srcid])
    e.set("ID", newid)
    if name is not None:
        e.set("name", name)
    if rect is not None:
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
    if cp is None:
        raise RuntimeError(("no_connection_panel", e.attrib.get("ID")))
    for c in cp:
        if c.tag == tag and c.attrib.get("name") == name:
            return c
    raise RuntimeError((e.attrib.get("ID"), tag, name))

def add_link(e, tag, name, wid, index):
    ET.SubElement(conn(e, tag, name), "link", {"w": wid, "i": str(index)})

def set_wire(e, nodes):
    w = e.find("Wire")
    if w is None:
        raise RuntimeError(("wire_component_missing", e.attrib.get("ID")))
    w.set("nodes", nodes)

# R40 FAST DISTRIBUTOR 2116 has power_out_5/6/7 unused.
# R41 consumes out_5 and out_6 for two independent D1 drain distributors.
dist_specs = [(3212, "power_out_5", "A"), (3272, "power_out_6", "B")]
dists = []
for x, outname, label in dist_specs:
    did = new_id()
    dist = clone_item("2283", did, f"QYZ R41 D1 EXTRA DRAIN DISTRIBUTOR {label}", f"{x},-688,56,64")
    clear_links(dist)

    wid = new_id()
    wire = clone_item("2284", wid, "", f"{x},-712,42,16")
    clear_links(wire)
    dcx = x + 28
    set_wire(wire, f"3500;250;3500;-720;{dcx};-720")
    add_link(items["2116"], "output", outname, wid, 0)
    add_link(dist, "input", "power_in", wid, 1)

    root.extend([dist, wire])
    dists.append({"item": dist, "id": did, "input_wire": wid, "dcx": dcx, "source_output": outname})

zones = [
    ("D1_Z1", "2301", "2302", "2303", "2304"),
    ("D1_Z2", "2305", "2306", "2307", "2308"),
    ("D1_Z3", "2309", "2310", "2311", "2312"),
    ("D1_Z4", "2313", "2314", "2315", "2316"),
    ("D1_Z5", "2317", "2318", "2319", "2320"),
]
created = []
for zi, (label, detector_id, pump_src, sig_src, pwr_src) in enumerate(zones):
    detector = items[detector_id]
    dx, dy, dw, dh = [float(v) for v in detector.get("rect").split(",")]
    detcx, detcy = dx + dw / 2, dy - dh / 2

    px, py, pw, ph = [float(v) for v in items[pump_src].get("rect").split(",")]
    for copy_idx, (distinfo, offset) in enumerate(zip(dists, (80, 160)), 1):
        pump_id, sig_id, pwr_id = new_id(), new_id(), new_id()
        npx = px + offset
        pump = clone_item(
            pump_src, pump_id,
            f"QYZ R41 EXTRA DRAIN PUMP {label} {copy_idx}",
            f"{int(npx)},{int(py)},{int(pw)},{int(ph)}"
        )
        sig = clone_item(sig_src, sig_id, "", f"{int(npx-75)},{int(py-22)},42,16")
        pwr = clone_item(pwr_src, pwr_id, "", f"{int(npx+13)},{int(py-22)},42,16")
        for e in (pump, sig, pwr):
            clear_links(e)

        pumpcx, pumpcy = npx + pw / 2, py - ph / 2
        set_wire(sig, f"{detcx:g};{detcy:g};{pumpcx:g};{detcy:g};{pumpcx:g};{pumpcy:g}")
        set_wire(
            pwr,
            f"{distinfo['dcx']:g};-720;{pumpcx:g};-720;{pumpcx:g};{pumpcy:g}"
        )
        add_link(detector, "output", "signal_out", sig_id, 0)
        add_link(pump, "input", "set_active", sig_id, 1)
        add_link(distinfo["item"], "output", f"power_out_{zi}", pwr_id, 0)
        add_link(pump, "input", "power_in", pwr_id, 1)
        root.extend([pump, sig, pwr])

        created.append({
            "zone": label,
            "copy": copy_idx,
            "detector": detector_id,
            "source_pump": pump_src,
            "pump": pump_id,
            "signal_wire": sig_id,
            "power_wire": pwr_id,
            "distributor": distinfo["id"],
            "distributor_output": zi,
            "rect": pump.get("rect"),
        })

OUTDIR.mkdir(parents=True, exist_ok=True)
xml = ET.tostring(root, encoding="utf-8", xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
        gz.write(xml)

(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R41 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R41.sub" />\n'
    '</contentpackage>\n',
    encoding="utf-8",
)

sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
report = {
    "sha256": sha,
    "size": OUT.stat().st_size,
    "new_distributors": [
        {"id": d["id"], "input_wire": d["input_wire"], "source_output": d["source_output"]}
        for d in dists
    ],
    "created_pumps": created,
}
print(json.dumps(report, ensure_ascii=True, indent=2))
if EXPECTED != "__EXPECTED_R41__" and sha != EXPECTED:
    raise SystemExit(f"R41 reproducibility failure: {sha} != {EXPECTED}")
