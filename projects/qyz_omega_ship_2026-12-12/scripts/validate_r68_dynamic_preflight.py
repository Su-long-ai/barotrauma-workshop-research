#!/usr/bin/env python3
from __future__ import annotations
import gzip,hashlib,json,pathlib,re,sys,xml.etree.ElementTree as ET

EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
if len(sys.argv)<3:
    raise SystemExit("usage: validate_r68_dynamic_preflight.py <r68.sub> <out.json>")

p=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
raw=p.read_bytes()
sha=hashlib.sha256(raw).hexdigest()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

hulls=list(root.iter("Hull"))
rooms=[e.attrib.get("roomname") or e.attrib.get("RoomName") or "" for e in hulls]
main_rooms=[x for x in rooms if re.match(r"^QYZ D[1-4] .+ Z[1-5]$",x)]

items=list(root.iter("Item"))
ids=[e.attrib.get("identifier","") for e in items]
stabilizers=sum(x=="singularityreactorstabilizer1" for x in ids)
turret_items=sum(any(c.tag=="Turret" for c in e) for e in items)
weapon_turrets=sum(
    e.attrib.get("identifier") not in {"plasmathruster","turrethardpoint"}
    and any(c.tag=="Turret" for c in e)
    for e in items
)
hardpoint_turrets=sum(
    e.attrib.get("identifier")=="turrethardpoint" and any(c.tag=="Turret" for c in e)
    for e in items
)
plasma_thruster_turrets=sum(
    e.attrib.get("identifier")=="plasmathruster" and any(c.tag=="Turret" for c in e)
    for e in items
)
turret_inventory=[]
for e in items:
    turret_children=[c for c in e if c.tag=="Turret"]
    if turret_children:
        turret_inventory.append({
            "id":e.attrib.get("ID"),
            "identifier":e.attrib.get("identifier",""),
            "name":e.attrib.get("name",""),
            "turret_count":len(turret_children),
        })

shoulder_pumps_present=all(
    any(
        e.attrib.get("ID")==str(i) and e.attrib.get("identifier")=="descendantsmallpump"
        for e in items
    )
    for i in (2298,2322)
)

r={
    "candidate":"R68-SHOULDER-MAINT",
    "sha256":sha,
    "main_d1_d4_hulls":len(main_rooms),
    "main_rooms":sorted(main_rooms),
    "singularity_stabilizers":stabilizers,
    "turret_items":turret_items,
    "weapon_turrets_excluding_nonweapons":weapon_turrets,
    "hardpoint_turrets":hardpoint_turrets,
    "plasma_thruster_turrets":plasma_thruster_turrets,
    "shoulder_pumps_present":shoulder_pumps_present,
    "turret_inventory":turret_inventory,
}
r["pass"]=(
    sha==EXPECTED
    and len(main_rooms)==20
    and stabilizers==3
    and turret_items==18
    and weapon_turrets==16
    and hardpoint_turrets==1
    and plasma_thruster_turrets==1
    and shoulder_pumps_present
)
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(r,ensure_ascii=False,indent=2))
raise SystemExit(0 if r["pass"] else 2)
