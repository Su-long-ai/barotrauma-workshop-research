import gzip, xml.etree.ElementTree as ET, hashlib
from pathlib import Path
SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R45_RUNTIME\QYZ-OMEGA_RUNTIME_R45.sub")
REF=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R44_RUNTIME\QYZ-OMEGA_RUNTIME_R44.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R47_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA_RUNTIME_R47.sub"

def parse(p):
    raw=p.read_bytes()
    return ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw), raw[:2]==b"\x1f\x8b"

root,was_gz=parse(SRC)
ref,_=parse(REF)
root.attrib["name"]=root.attrib.get("name","").replace("R45","R47")
root.attrib["description"]=(root.attrib.get("description","")+
    " | R47: restored D1 horizontal door gap-bound Path waypoints 1887-1890 while retaining R45 near-door nodes.").strip(" |")

def byid(r,i):
    return next((x for x in r.iter() if x.attrib.get("ID")==str(i)),None)

parent_map={c:p for p in root.iter() for c in p}
# Waypoint container: use parent of any existing top-level WayPoint.
sample=next(root.iter("WayPoint"))
container=parent_map[sample]
pairs=[
 (1887,2457,2458),
 (1888,2459,2460),
 (1889,2461,2462),
 (1890,2463,2464),
]
for center,left,right in pairs:
    if byid(root,center) is not None:
        raise RuntimeError(f"center {center} already exists")
    refwp=byid(ref,center)
    if refwp is None: raise RuntimeError(f"missing ref {center}")
    new=ET.fromstring(ET.tostring(refwp,encoding="utf-8"))
    # ensure exact intended links
    new.attrib["linkedto0"]=str(left);new.attrib["linkedto1"]=str(right)
    # insert before first waypoint with larger ID for stable layout
    inserted=False
    children=list(container)
    for idx,ch in enumerate(children):
        if ch.tag=="WayPoint":
            try: cid=int(ch.attrib.get("ID","999999"))
            except: cid=999999
            if cid>center:
                container.insert(idx,new);inserted=True;break
    if not inserted: container.append(new)
    for nid,other in ((left,right),(right,left)):
        wp=byid(root,nid)
        if wp is None: raise RuntimeError(f"missing near wp {nid}")
        # replace direct peer link with center, preserving slot key
        found=False
        for k,v in list(wp.attrib.items()):
            if k.startswith("linkedto") and v==str(other):
                wp.attrib[k]=str(center);found=True
        if not found:
            # tolerate if already points nowhere; append next slot
            used=[int(k[8:]) for k in wp.attrib if k.startswith("linkedto") and k[8:].isdigit()]
            slot=0
            while slot in used: slot+=1
            wp.attrib[f"linkedto{slot}"]=str(center)

outxml=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(outxml,compresslevel=9) if was_gz else outxml)
(OUTDIR/"filelist.xml").write_text(
'<?xml version="1.0" encoding="utf-8"?>\n'
'<contentpackage name="QYZ OMEGA R47 RUNTIME" corepackage="false" modversion="R47" gameversion="1.15.38.1">\n'
'  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R47.sub" />\n'
'</contentpackage>\n',encoding="utf-8")
# verify
vr,_=parse(DST)
for center,left,right in pairs:
    c=byid(vr,center); assert c is not None
    assert c.attrib.get("gap")
    links={v for k,v in c.attrib.items() if k.startswith("linkedto")}
    assert links=={str(left),str(right)}
    for nid in (left,right):
        wp=byid(vr,nid)
        assert any(k.startswith("linkedto") and v==str(center) for k,v in wp.attrib.items())
print("BUILT",DST)
print("NAME",vr.attrib.get("name"))
print("SIZE",DST.stat().st_size)
print("SHA256",hashlib.sha256(DST.read_bytes()).hexdigest())
for center,left,right in pairs:
 print(center,byid(vr,center).attrib)
