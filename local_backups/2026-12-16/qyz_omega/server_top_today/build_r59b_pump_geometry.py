import gzip
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SRC = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R59A_RUNTIME\QYZ-OMEGA-RUNTIME_R59A.sub")
OUTDIR = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R59B_RUNTIME")
DST = OUTDIR / "QYZ-OMEGA-RUNTIME_R59B.sub"

def rect4(s):
    return list(map(float, s.split(",")))

def center(rect):
    x, y, w, h = rect4(rect)
    return (x + w / 2.0, y - h / 2.0)

def contains(rect, pt):
    x, y, w, h = rect4(rect)
    px, py = pt
    return x <= px <= x + w and y - h <= py <= y

raw = SRC.read_bytes()
gz = raw[:2] == b"\x1f\x8b"
root = ET.fromstring(gzip.decompress(raw) if gz else raw)

hulls = [e for e in root.iter() if e.tag.lower() == "hull" and e.attrib.get("rect")]
changes = []

for item in root.iter("Item"):
    if item.attrib.get("identifier") != "descendantsmallpump":
        continue
    pt = center(item.attrib["rect"])
    containing = [h for h in hulls if contains(h.attrib["rect"], pt)]
    if not containing:
        continue
    hull = containing[0]
    room = hull.attrib.get("RoomName", "")
    if not re.match(r"^QYZ D[1-4] ", room):
        continue

    x, old_y, w, h = rect4(item.attrib["rect"])
    hull_x, hull_top, hull_w, hull_h = rect4(hull.attrib["rect"])

    # The original pumps sit inside the ~48 px deck/shell thickness.
    # Place the pump immediately below that structural band:
    # item top = hull top - 48, so its 44 px body is fully inside the room.
    new_y = hull_top - 48.0
    def fmt(v):
        return str(int(v)) if float(v).is_integer() else str(v)
    item.attrib["rect"] = ",".join(map(fmt, [x, new_y, w, h]))
    changes.append({
        "item_id": item.attrib.get("ID"),
        "room": room,
        "old_rect": ",".join(map(fmt, [x, old_y, w, h])),
        "new_rect": item.attrib["rect"],
        "delta_y": new_y - old_y,
    })

if len(changes) != 20:
    raise RuntimeError(f"expected exactly 20 D1-D4 small-pump moves, got {len(changes)}")

old_name = root.attrib.get("name", "")
if "R59A" not in old_name:
    raise RuntimeError(f"unexpected source name: {old_name!r}")
root.attrib["name"] = old_name.replace("R59A Z1 PLATFORM", "R59B PUMP GEOMETRY")
root.attrib["description"] = (
    root.attrib.get("description", "")
    + " | R59B: move only the 20 D1-D4 descendant small pumps out of deck/shell thickness into their existing hulls; wiring, prefabs, values, hulls and navigation graph unchanged."
)

out = ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out, compresslevel=9) if gz else out)
(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R59B RUNTIME" corepackage="false" modversion="R59B" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R59B.sub" />\n'
    '</contentpackage>\n',
    encoding="utf-8",
)

vraw = DST.read_bytes()
vroot = ET.fromstring(gzip.decompress(vraw) if vraw[:2] == b"\x1f\x8b" else vraw)
assert "R59B PUMP GEOMETRY" in vroot.attrib.get("name", "")
vhulls = [e for e in vroot.iter() if e.tag.lower() == "hull" and e.attrib.get("rect")]
moved = []
for item in vroot.iter("Item"):
    if item.attrib.get("identifier") != "descendantsmallpump":
        continue
    pt = center(item.attrib["rect"])
    hs = [h for h in vhulls if contains(h.attrib["rect"], pt)]
    if hs and re.match(r"^QYZ D[1-4] ", hs[0].attrib.get("RoomName", "")):
        x, y, w, h = rect4(item.attrib["rect"])
        _, hy, _, _ = rect4(hs[0].attrib["rect"])
        assert abs(y - (hy - 48.0)) < 0.01
        moved.append(item.attrib.get("ID"))
assert len(moved) == 20

print("READY_SCRIPT_RESULT", DST)
print("source_sha256", hashlib.sha256(raw).hexdigest())
print("sha256", hashlib.sha256(DST.read_bytes()).hexdigest())
print("changes", len(changes))
for c in changes:
    print(c)
