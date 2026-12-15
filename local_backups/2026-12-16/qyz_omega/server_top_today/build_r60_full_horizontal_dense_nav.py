from __future__ import annotations

import gzip
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R59A_RUNTIME\QYZ-OMEGA-RUNTIME_R59A.sub")
OUTDIR = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R60_RUNTIME")
DST = OUTDIR / "QYZ-OMEGA-RUNTIME_R60.sub"
EXPECTED_SRC_SHA = "b6c7f4311a718b670a62089d3d03bc1ef7fc1712a65c71cc46519dffb04ffef3"

raw = SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED_SRC_SHA
gz = raw[:2] == b"\x1f\x8b"
root = ET.fromstring(gzip.decompress(raw) if gz else raw)

wps = {e.attrib["ID"]: e for e in root.iter() if e.tag == "WayPoint" and e.attrib.get("ID")}
gaps = {e.attrib["ID"]: e for e in root.iter() if e.tag == "Gap" and e.attrib.get("ID")}

def links(e: ET.Element) -> list[str]:
    return [v for k, v in e.attrib.items() if k.startswith("linkedto")]

def set_links(e: ET.Element, ids: list[str]) -> None:
    for k in list(e.attrib):
        if k.startswith("linkedto"):
            del e.attrib[k]
    for n, ident in enumerate(ids):
        e.set(f"linkedto{n}", str(ident))

def replace_link(e: ET.Element, old: str, new: str) -> None:
    cur = links(e)
    assert old in cur, (e.attrib.get("ID"), old, cur)
    out: list[str] = []
    for x in cur:
        y = new if x == old else x
        if y not in out:
            out.append(y)
    set_links(e, out)

next_id = 2501
created: list[str] = []

def new_wp(x: int, y: int, linked: list[str], gap: str | None = None) -> str:
    global next_id
    ident = str(next_id)
    next_id += 1
    assert ident not in wps
    attrs = {
        "ID": ident, "x": str(x), "y": str(y),
        "spawn": "Path", "IsDisabled": "false", "Layer": "",
    }
    if gap is not None:
        attrs["gap"] = gap
    e = ET.Element("WayPoint", attrs)
    set_links(e, linked)
    root.append(e)
    wps[ident] = e
    created.append(ident)
    return ident

# D1: preserve the already-proven R52 dense path at x=3144 (gap 1840).
# Fill only the other 3 D1 dividers with the same shape:
# center hub -> dense row y494 -> ConnectedGap node y518 -> dense row -> center hub.
d1_specs = [
    # boundary, gap, left center, existing left-side, existing right-side, right center
    (1544, "1830", "1862", "2457", "2458", "1863"),
    (2344, "1835", "1863", "2459", "2460", "1864"),
    (3944, "1845", "1865", "2463", "2464", "1866"),
]
for bx, gid, lc, ls, rs, rc in d1_specs:
    assert gid in gaps and gaps[gid].attrib.get("horizontal") == "true"
    wps[ls].set("x", str(bx - 50)); wps[ls].set("y", "494")
    wps[rs].set("x", str(bx + 50)); wps[rs].set("y", "494")

    l1 = new_wp(bx - 350, 494, [])
    l2 = new_wp(bx - 250, 494, [])
    l3 = new_wp(bx - 150, 494, [])
    gw = new_wp(bx, 518, [], gid)
    r1 = new_wp(bx + 150, 494, [])
    r2 = new_wp(bx + 250, 494, [])
    r3 = new_wp(bx + 350, 494, [])

    replace_link(wps[lc], ls, l1)
    replace_link(wps[rc], rs, r3)
    set_links(wps[l1], [lc, l2])
    set_links(wps[l2], [l1, l3])
    set_links(wps[l3], [l2, ls])
    set_links(wps[ls], [l3, gw])
    set_links(wps[gw], [ls, rs])
    set_links(wps[rs], [gw, r1])
    set_links(wps[r1], [rs, r2])
    set_links(wps[r2], [r1, r3])
    set_links(wps[r3], [r2, rc])

# R52 D1 Z3<->Z4 is the causal-A/B validated reference and is left intact.
assert wps["1889"].attrib.get("gap") == "1840"
assert wps["1889"].attrib.get("x") == "3144"
assert wps["1889"].attrib.get("y") == "518"
for i in ["2465","2466","2467","2468","2469","2470"]:
    assert i in wps

# D2-D4: all 12 dividers already have a ConnectedGap waypoint, but each side
# currently jumps ~400px directly from zone center to the gap. R52 established
# that sparse horizontal segments are the failure mode. Replace each long edge
# by 100px-pitch nodes while retaining the existing gap waypoint and all geometry.
rows = [
    # y, [(boundary x, gap waypoint id, gap id, left center, right center), ...]
    (256, [
        (1544,"1891","1831","1867","1868"),
        (2344,"1892","1836","1868","1869"),
        (3144,"1893","1841","1869","1870"),
        (3944,"1894","1846","1870","1871"),
    ]),
    (0, [
        (1544,"1895","1832","1872","1873"),
        (2344,"1896","1837","1873","1874"),
        (3144,"1897","1842","1874","1875"),
        (3944,"1898","1847","1875","1876"),
    ]),
    (-256, [
        (1544,"1899","1833","1877","1878"),
        (2344,"1900","1838","1878","1879"),
        (3144,"1901","1843","1879","1880"),
        (3944,"1902","1848","1880","1881"),
    ]),
]
for y, specs in rows:
    for bx, gwp, gid, lc, rc in specs:
        assert wps[gwp].attrib.get("gap") == gid
        assert int(float(wps[gwp].attrib.get("x", "-999"))) == bx
        # Preserve any non-horizontal extra links on the center hubs; replace only
        # the direct hub<->gap edge being densified.
        l1 = new_wp(bx - 300, y, [])
        l2 = new_wp(bx - 200, y, [])
        l3 = new_wp(bx - 100, y, [])
        r1 = new_wp(bx + 100, y, [])
        r2 = new_wp(bx + 200, y, [])
        r3 = new_wp(bx + 300, y, [])

        replace_link(wps[lc], gwp, l1)
        replace_link(wps[rc], gwp, r3)
        set_links(wps[l1], [lc, l2])
        set_links(wps[l2], [l1, l3])
        set_links(wps[l3], [l2, gwp])
        # Keep the gap waypoint as the sole crossing node, now linked to near nodes.
        extra = [x for x in links(wps[gwp]) if x not in {lc, rc}]
        set_links(wps[gwp], [l3, r1] + extra)
        set_links(wps[r1], [gwp, r2])
        set_links(wps[r2], [r1, r3])
        set_links(wps[r3], [r2, rc])

# Validate all explicit Path links are reciprocal after edits.
bad: list[tuple[str,str]] = []
for ident, e in wps.items():
    for j in links(e):
        if j in wps and ident not in links(wps[j]):
            bad.append((ident, j))
assert not bad, bad[:20]

# The Path navigation graph must remain a single connected component.
# Human/Cargo/other spawn waypoints are intentionally not part of this check.
path_ids = {i for i,e in wps.items() if e.attrib.get("spawn") == "Path"}
adj = {i: set(j for j in links(wps[i]) if j in path_ids) for i in path_ids}
seen=set(); stack=[next(iter(path_ids))]
while stack:
    u=stack.pop()
    if u in seen: continue
    seen.add(u)
    stack.extend(adj[u]-seen)
assert len(seen)==len(path_ids), (len(seen),len(path_ids))

root.set("name", "乾元·极 [R60 FULL H-DENSE]")
root.set(
    "description",
    root.attrib.get("description","")
    + " | R60: generalize the R52-proven dense horizontal AI path template across all D1-D4 zone dividers. "
      "Adds missing D1 ConnectedGap path nodes and densifies the 12 existing D2-D4 gap approaches; "
      "hulls, structures, doors, equipment, wiring and prefab values unchanged."
)

out=ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out, 9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R60 Runtime" corepackage="false" modversion="R60" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R60.sub" />'
    '</contentpackage>\n',
    encoding="utf-8",
)
print("READY_SCRIPT_RESULT", DST)
print("source_sha256", hashlib.sha256(raw).hexdigest())
print("sha256", hashlib.sha256(DST.read_bytes()).hexdigest())
print("new_waypoints", len(created))
print("path_waypoints", len(path_ids))
print("connected", len(seen)==len(path_ids))
