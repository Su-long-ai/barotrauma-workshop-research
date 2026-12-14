#!/usr/bin/env python3
import gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE=pathlib.Path(__file__).resolve().parents[1]
SRC=BASE/"runtime"/"QYZ_OMEGA_R39_RUNTIME"/"QYZ-OMEGA_RUNTIME_R39.sub"
OUTDIR=BASE/"runtime"/"QYZ_OMEGA_R40_RUNTIME"
OUT=OUTDIR/"QYZ-OMEGA_RUNTIME_R40.sub"

root=ET.fromstring(gzip.decompress(SRC.read_bytes()))
root.set("name","乾元·极 [R40 RUNTIME]")
note="R40: redistribute six of the existing 16 emergency combat-diving-suit lockers from D1/D5 to D2/D3/D4 AI path-adjacent positions; total emergency suits unchanged."
desc=root.get("description") or ""
if note not in desc: root.set("description",(desc+" | "+note).strip(" |"))

items={e.get("ID"):e for e in root if e.tag=="Item" and e.get("ID")}
# Three D1 + three D5 lockers moved; total locker/suit/tank counts unchanged.
moves={
    "1521":(1945.5,320),   # center ~1970,256 -> D2 Z2
    "1524":(2855.5,320),   # center ~2880,256 -> D2 Z3
    "1528":(1075.5,64),    # center ~1100,0 -> D3 Z1
    "1529":(4415.5,44),    # center ~4440,-20 -> D3 Z5
    "1531":(1015.5,-152),  # center ~1040,-216 -> D4 Z1
    "1534":(1845.5,-162),  # center ~1870,-226 -> D4 Z2
}
changes=[]
for lid,(x,y) in moves.items():
    locker=items[lid]
    if locker.get("identifier")!="descendantdivingsuitlocker": raise RuntimeError((lid,locker.get("identifier")))
    cont=locker.find("ItemContainer"); sid=cont.get("contained") if cont is not None else None
    suit=items.get(sid)
    if suit is None or suit.get("identifier")!="combatdivingsuit": raise RuntimeError((lid,sid))
    sc=suit.find("ItemContainer"); oid=sc.get("contained") if sc is not None else None
    oxy=items.get(oid)
    if oxy is None or oxy.get("identifier")!="oxygentank": raise RuntimeError((lid,sid,oid))
    old={"locker":locker.get("rect"),"suit":suit.get("rect"),"oxygen":oxy.get("rect")}
    locker.set("rect",f"{x:g},{y:g},49,128")
    # Keep contained item coordinates near the relocated locker, mirroring R39's serialization pattern.
    suit.set("rect",f"{x-15:g},{y-34:g},78,60")
    oxy.set("rect",f"{x+18:g},{y-48:g},12,33")
    changes.append({"locker":lid,"suit":sid,"oxygen":oid,"old":old,
                    "new":{"locker":locker.get("rect"),"suit":suit.get("rect"),"oxygen":oxy.get("rect")}})

OUTDIR.mkdir(parents=True,exist_ok=True)
xml=ET.tostring(root,encoding="utf-8",xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0) as gz: gz.write(xml)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R40 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R40.sub" />\n'
    '</contentpackage>\n',encoding="utf-8")
print(json.dumps({"sha256":hashlib.sha256(OUT.read_bytes()).hexdigest(),"size":OUT.stat().st_size,"moves":changes},ensure_ascii=True,indent=2))
