from __future__ import annotations

import gzip
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R63_RUNTIME\QYZ-OMEGA-RUNTIME_R63.sub")
OUTDIR = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R64_RUNTIME")
DST = OUTDIR / "QYZ-OMEGA-RUNTIME_R64.sub"
EXPECTED_PARENT = "712a10a2ad21b67ce5696c048fda4d1efd15fac7430273a1afdaa08bdf17d1f8"

raw = SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED_PARENT
gz = raw[:2] == b"\x1f\x8b"
root = ET.fromstring(gzip.decompress(raw) if gz else raw)

reactors = [e for e in root.iter("Item") if e.attrib.get("identifier") == "singularityreactor"]
stabs = [e for e in root.iter("Item") if e.attrib.get("identifier") == "singularityreactorstabilizer1"]
assert len(reactors) == 1, len(reactors)
assert len(stabs) == 3, len(stabs)

reactor = reactors[0]
stabs.sort(key=lambda e: int(e.attrib["ID"]))
rid = reactor.attrib["ID"]
sids = [e.attrib["ID"] for e in stabs]

# This candidate fixes only the missing official MapEntity links.
# Official Home & Harbor submarines serialize them bidirectionally via the "linked" attribute.
assert reactor.attrib.get("linked") in (None, ""), reactor.attrib.get("linked")
assert all(s.attrib.get("linked") in (None, "") for s in stabs), [s.attrib.get("linked") for s in stabs]

reactor.set("linked", ",".join(sids))
for s in stabs:
    s.set("linked", rid)

root.set("name", "乾元·极 [R64 STABILIZED]")
root.set(
    "description",
    root.attrib.get("description", "")
    + " | R64: retain R63 D5 non-transit navigation and add only the missing official bidirectional MapEntity links "
      "between singularity reactor 1446 and stabilizers 1447/1448/1449. This allows HomeAndHarbor.SingularityReactor "
      "OnMapLoaded() to populate its stabilizer list and restores nonzero containment capacity. No prefab values, wiring, "
      "positions, hulls, doors, gaps, or physical geometry changed."
)

out = ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out, 9) if gz else out)
(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R64 Runtime" corepackage="false" modversion="R64" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R64.sub" />'
    '</contentpackage>\n',
    encoding="utf-8",
)

vraw = DST.read_bytes()
vroot = ET.fromstring(gzip.decompress(vraw) if vraw[:2] == b"\x1f\x8b" else vraw)
vr = [e for e in vroot.iter("Item") if e.attrib.get("identifier")=="singularityreactor"]
vs = sorted([e for e in vroot.iter("Item") if e.attrib.get("identifier")=="singularityreactorstabilizer1"], key=lambda e:int(e.attrib["ID"]))
assert len(vr)==1 and len(vs)==3
assert vr[0].attrib.get("linked") == ",".join(sids)
assert [e.attrib.get("linked") for e in vs] == [rid,rid,rid]

print("READY_SCRIPT_RESULT", DST)
print("parent_sha256", hashlib.sha256(raw).hexdigest())
print("sha256", hashlib.sha256(DST.read_bytes()).hexdigest())
print("reactor_id", rid)
print("stabilizer_ids", sids)
print("reactor_linked", vr[0].attrib.get("linked"))
print("stabilizer_linked", [e.attrib.get("linked") for e in vs])
