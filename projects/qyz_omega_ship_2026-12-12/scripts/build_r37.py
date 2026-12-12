#!/usr/bin/env python3
import gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R36_RUNTIME" / "QYZ-OMEGA_RUNTIME_R36.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R37_RUNTIME"
OUT = OUTDIR / "QYZ-OMEGA_RUNTIME_R37.sub"
EXPECTED = "3e26de6b9930edb80a6dadb85bc70e5d91cddbb234e5c1f740c73d8c3b427584"

OUTDIR.mkdir(parents=True, exist_ok=True)
root = ET.fromstring(gzip.decompress(SRC.read_bytes()))
root.set("name", "乾元·极 [R37 RUNTIME]")
note = "R37 test: power legacy main engine from conventional reactor engine bus."
desc = root.attrib.get("description", "")
if note not in desc:
    root.set("description", (desc + " | " + note).strip(" |"))

items = {e.attrib.get("ID"): e for e in root.iter("Item") if e.attrib.get("ID")}
legacy = items["425"].find("ConnectionPanel")
removed = 0
for conn in legacy:
    if conn.tag == "output" and conn.attrib.get("name") == "power_out_4":
        for link in list(conn.findall("link")):
            if link.attrib.get("w") == "60":
                conn.remove(link)
                removed += 1

mainbus = items["1646"].find("ConnectionPanel")
added = 0
for conn in mainbus:
    if conn.tag == "output" and conn.attrib.get("name") == "power":
        if not any(l.attrib.get("w") == "60" for l in conn.findall("link")):
            ET.SubElement(conn, "link", {"w":"60","i":"0"})
            added = 1

if removed != 1 or added != 1:
    raise RuntimeError({"removed":removed,"added":added})

xml = ET.tostring(root, encoding="utf-8", xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
        gz.write(xml)

(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R37 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R37.sub" />\n'
    '</contentpackage>\n',
    encoding="utf-8",
)

sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
report = {"sha256":sha,"size":OUT.stat().st_size,"wire60_removed_from_425":removed,"wire60_added_to_1646":added}
print(json.dumps(report, ensure_ascii=True, indent=2))
if sha != EXPECTED:
    raise SystemExit(f"R37 reproducibility failure: {sha} != {EXPECTED}")
