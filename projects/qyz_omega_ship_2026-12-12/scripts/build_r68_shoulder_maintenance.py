#!/usr/bin/env python3
from __future__ import annotations
import gzip,hashlib,pathlib,sys,xml.etree.ElementTree as ET

if len(sys.argv)<3:
    raise SystemExit("usage: build_r68_shoulder_maintenance.py <r67.sub> <outdir>")
src=pathlib.Path(sys.argv[1])
outdir=pathlib.Path(sys.argv[2])
dst=outdir/"QYZ-OMEGA-RUNTIME_R68.sub"
EXPECTED="8f12c5d3b5ccc85aca7ebf675fcc7d679967a8febcfd77475a33c0f258272264"
EXPECTED_OUTPUT="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
# Freeze the gzip header timestamp to the already-materialized canonical R68 artifact.
# Without this, gzip.compress(..., mtime=None) makes byte-identical XML produce a new SHA on every build.
GZIP_MTIME=1797360502  # 2026-12-15T18:48:22Z

raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)

wps={e.attrib["ID"]:e for e in root.iter("WayPoint") if e.attrib.get("ID")}
topids={int(e.attrib["ID"]) for e in list(root) if e.attrib.get("ID","").isdigit()}
assert max(topids)==2563,max(topids)
assert all(str(i) not in wps for i in range(2564,2576))

def links(e):
    pairs=[]
    for k,v in e.attrib.items():
        if not k.startswith("linkedto"):continue
        try:n=int(k[8:])
        except ValueError:n=999999
        pairs.append((n,v))
    return [v for _,v in sorted(pairs)]

def setlinks(e,vals):
    for k in list(e.attrib):
        if k.startswith("linkedto"):del e.attrib[k]
    for i,v in enumerate(vals):e.set(f"linkedto{i}",v)

# Dead-end service branches only. Both cross an already-open D1 Command/Medical <-> shoulder
# room gap at y=512; no door, hull, gap, item, wire or structure is changed.
branches=[
    ("left","1862",[
        ("2564",1044,512),("2565",944,512),("2566",844,512),
        ("2567",794,512),("2568",694,512),("2569",594,512),
    ]),
    ("right","1866",[
        ("2570",4424,512),("2571",4524,512),("2572",4624,512),
        ("2573",4654,512),("2574",4754,512),("2575",4854,512),
    ]),
]
for side,anchor,specs in branches:
    assert anchor in wps
    prev=anchor
    for nid,x,y in specs:
        wp=ET.Element("WayPoint",{
            "ID":nid,"spawn":"Path","x":str(x),"y":str(y),
            "Layer":"","IsDisabled":"false","linkedto0":prev
        })
        root.append(wp)
        wps[nid]=wp
        pl=links(wps[prev]);assert nid not in pl
        pl.append(nid);setlinks(wps[prev],pl)
        prev=nid

root.set("name","乾元·极 [R68 SHOULDER MAINT]")
root.set(
    "description",
    root.attrib.get("description","")
    +" | R68: add two dead-end Path service branches from D1 Command/Medical Z1/Z5 "
      "through the existing shoulder gaps into QYZ LEFT/RIGHT D1 SHOULDER so native AI "
      "can reach the two damageable emergency drain pumps (2298/2322). "
      "No items, pumps, wires, hulls, gaps, doors, structures or prefab values changed."
)

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
outdir.mkdir(parents=True,exist_ok=True)
dst.write_bytes(gzip.compress(out,9,mtime=GZIP_MTIME) if gz else out)
assert hashlib.sha256(dst.read_bytes()).hexdigest()==EXPECTED_OUTPUT, hashlib.sha256(dst.read_bytes()).hexdigest()
(outdir/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R68 Runtime" corepackage="false" modversion="R68" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R68.sub" />'
    '</contentpackage>\n',
    encoding="utf-8"
)

# Local invariants.
vr=ET.fromstring(gzip.decompress(dst.read_bytes()) if gz else dst.read_bytes())
vw={e.attrib["ID"]:e for e in vr.iter("WayPoint") if e.attrib.get("ID")}
for side,anchor,specs in branches:
    chain=[anchor]+[x[0] for x in specs]
    for a,b in zip(chain,chain[1:]):
        assert b in links(vw[a]) and a in links(vw[b]),(a,b)
    for (_,x1,y1),(_,x2,y2) in zip(specs,specs[1:]):
        assert ((x2-x1)**2+(y2-y1)**2)**0.5<=100.0001
# R63 no-transit cuts still absent.
assert "1904" not in links(vw["1884"]) and "1884" not in links(vw["1904"])
assert "1906" not in links(vw["1885"]) and "1885" not in links(vw["1906"])

print("parent_sha256",EXPECTED)
print("sha256",hashlib.sha256(dst.read_bytes()).hexdigest())
print("gzip_mtime",GZIP_MTIME)
print("bytes",dst.stat().st_size)
print("new_waypoints",list(range(2564,2576)))
