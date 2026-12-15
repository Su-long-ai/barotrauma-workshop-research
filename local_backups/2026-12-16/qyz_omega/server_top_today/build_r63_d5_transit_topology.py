from __future__ import annotations

import gzip
import hashlib
from collections import deque
from pathlib import Path
import xml.etree.ElementTree as ET

SRC = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R62_RUNTIME\QYZ-OMEGA-RUNTIME_R62.sub")
OUTDIR = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R63_RUNTIME")
DST = OUTDIR / "QYZ-OMEGA-RUNTIME_R63.sub"
EXPECTED_PARENT = "68ff9284a00fb06ac5332c30b6a54f1ee4ab72b4ee79f25f2174705acca45351"

# Two D5 horizontal transit edges only.
# Preserve D4<->D5 service portals and preserve reachability of all five D5 zones:
#   Z1-Z2 via D4 Z1, Z3-Z4 via D4 Z3, Z5 via D4 Z5.
CUT_EDGES = {frozenset(("1884", "1904")), frozenset(("1885", "1906"))}

raw = SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED_PARENT
gz = raw[:2] == b"\x1f\x8b"
root = ET.fromstring(gzip.decompress(raw) if gz else raw)

wps = {e.attrib["ID"]: e for e in root.iter("WayPoint") if e.attrib.get("ID") and e.attrib.get("spawn", "") == "Path"}
assert all(all(x in wps for x in edge) for edge in CUT_EDGES)

def get_links(wp: ET.Element) -> list[str]:
    pairs = []
    for k, v in wp.attrib.items():
        if k.startswith("linkedto"):
            try:
                idx = int(k[len("linkedto"):])
            except ValueError:
                idx = 10**9
            pairs.append((idx, v))
    return [v for _, v in sorted(pairs)]

def set_links(wp: ET.Element, links: list[str]) -> None:
    for k in list(wp.attrib):
        if k.startswith("linkedto"):
            del wp.attrib[k]
    for i, v in enumerate(links):
        wp.set(f"linkedto{i}", v)

before = {wid: get_links(wp) for wid, wp in wps.items()}
removed = []
for edge in CUT_EDGES:
    a, b = tuple(edge)
    for u, v in ((a, b), (b, a)):
        links = get_links(wps[u])
        assert v in links, (u, v, links)
        links.remove(v)
        set_links(wps[u], links)
        removed.append((u, v))

assert len(removed) == 4

# Verify no unrelated Path link changed.
after = {wid: get_links(wp) for wid, wp in wps.items()}
for wid in wps:
    expected = [v for v in before[wid] if frozenset((wid, v)) not in CUT_EDGES]
    assert after[wid] == expected, (wid, before[wid], after[wid], expected)

# Verify entire Path graph remains one connected component.
adj = {wid: set() for wid in wps}
for u, wp in wps.items():
    for v in get_links(wp):
        if v in wps:
            adj[u].add(v)
            adj[v].add(u)
start = next(iter(wps))
seen = {start}
q = deque([start])
while q:
    u = q.popleft()
    for v in adj[u]:
        if v not in seen:
            seen.add(v)
            q.append(v)
assert len(seen) == len(wps), (len(seen), len(wps))

# Explicitly preserve the three D4<->D5 service portals.
for a, b in [("1911", "1925"), ("1916", "1929"), ("1921", "1933")]:
    assert b in adj[a] and a in adj[b], (a, b)

root.set("name", "乾元·极 [R63 D5 TRANSIT]")
root.set(
    "description",
    root.attrib.get("description", "")
    + " | R63: retain R62 pump/grid/nav fixes and remove only two D5 horizontal Path transit edges "
      "(Z2-Z3 and Z4-Z5). D5 remains fully serviceable through the D4 Z1/Z3/Z5 vertical portals, "
      "but the semi-flooded ballast/service deck can no longer be used as a cross-ship shortcut by generic AI navigation. "
      "No doors, gaps, hulls, items, wires, prefab values, or physical geometry changed."
)

out = ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out, 9) if gz else out)
(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R63 Runtime" corepackage="false" modversion="R63" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R63.sub" />'
    '</contentpackage>\n',
    encoding="utf-8",
)

vraw = DST.read_bytes()
vroot = ET.fromstring(gzip.decompress(vraw) if vraw[:2] == b"\x1f\x8b" else vraw)
assert vroot.attrib.get("name") == "乾元·极 [R63 D5 TRANSIT]"
print("READY_SCRIPT_RESULT", DST)
print("parent_sha256", hashlib.sha256(raw).hexdigest())
print("sha256", hashlib.sha256(DST.read_bytes()).hexdigest())
print("path_waypoints", len(wps))
print("removed_directed_links", removed)
print("connected_nodes", len(seen))
