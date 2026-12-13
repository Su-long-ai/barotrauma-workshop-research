#!/usr/bin/env python3
import gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R38_RUNTIME" / "QYZ-OMEGA_RUNTIME_R38.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R39_RUNTIME"
OUT = OUTDIR / "QYZ-OMEGA_RUNTIME_R39.sub"

root = ET.fromstring(gzip.decompress(SRC.read_bytes()))
root.set("name", "乾元·极 [R39 RUNTIME]")
note = "R39: stock 16 existing main-sub diving-suit lockers with vanilla/DLC combat diving suits and oxygen tanks for emergency AI survivability."
desc = root.attrib.get("description", "")
if note not in desc:
    root.set("description", (desc + " | " + note).strip(" |"))

used = {int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID", "").isdigit()}
nextid = max(used) + 1
def new_id():
    global nextid
    while nextid in used:
        nextid += 1
    v = str(nextid); used.add(nextid); nextid += 1
    return v

items = {e.attrib.get("ID"): e for e in root if e.tag == "Item" and e.attrib.get("ID")}
locker_ids = ["1521","1522","1523","1524","1525","1526","1527","1528",
              "1529","1530","1531","1532","1533","1534","1477","1479"]

created=[]
for lid in locker_ids:
    locker=items[lid]
    if locker.attrib.get("identifier")!="descendantdivingsuitlocker":
        raise RuntimeError((lid, locker.attrib.get("identifier")))
    container=locker.find("ItemContainer")
    if container is None:
        raise RuntimeError(f"locker {lid} missing ItemContainer")
    if container.attrib.get("contained"):
        raise RuntimeError(f"locker {lid} already contains {container.attrib.get('contained')}")
    x,y,w,h=[int(float(v)) for v in locker.attrib["rect"].split(",")]
    sid, oid = new_id(), new_id()
    suit=ET.Element("Item", {
        "name":"", "identifier":"combatdivingsuit", "ID":sid,
        "markedfordeconstruction":"false",
        "rect":f"{x-15},{y-34},78,60",
        "NonInteractable":"False","NonPlayerTeamInteractable":"False","AllowSwapping":"True",
        "Rotation":"0","ImpactTolerance":"0","ImpactDamage":"0","ImpactDamageProbability":"1",
        "Scale":"0.5","SpriteColor":"255,255,255,255","InventoryIconColor":"255,255,255,255",
        "ContainerColor":"255,255,255,255","OnInsertedEffectsApplied":"True",
        "OffsetOnSelectedMultiplier":"1","HasBeenInstantiatedOnce":"True",
        "InvulnerableToDamage":"False","Tags":"human,diving,light,deepdiving",
        "DisplaySideBySideWhenLinked":"False","DisallowedUpgrades":"",
        "SpriteDepth":"0.55","HiddenInGame":"False","conditionpercentage":"100"})
    ET.SubElement(suit,"ItemContainer",{
        "ContainableRestrictions":"","AutoFill":"True","PickingTime":"0","CanBePicked":"False",
        "LockGuiFramePosition":"False","GuiFrameOffset":"0,0","AllowInGameEditing":"True",
        "Msg":"","contained":oid,"ExtraStackSize":"0"})
    tank=ET.Element("Item", {
        "name":"", "identifier":"oxygentank", "ID":oid,
        "markedfordeconstruction":"false",
        "rect":f"{x+18},{y-48},12,33",
        "NonInteractable":"False","NonPlayerTeamInteractable":"False","AllowSwapping":"True",
        "Rotation":"0","ImpactTolerance":"0","ImpactDamage":"0","ImpactDamageProbability":"1",
        "Scale":"0.5","SpriteColor":"255,255,255,255","InventoryIconColor":"255,255,255,255",
        "ContainerColor":"255,255,255,255","OnInsertedEffectsApplied":"True",
        "OffsetOnSelectedMultiplier":"1","HasBeenInstantiatedOnce":"True",
        "InvulnerableToDamage":"False","Tags":"smallitem,oxygensource,refillableoxygensource",
        "DisplaySideBySideWhenLinked":"False","DisallowedUpgrades":"",
        "SpriteDepth":"0.55","HiddenInGame":"False","conditionpercentage":"100"})
    container.set("contained",sid)
    root.append(suit); root.append(tank)
    created.append({"locker":lid,"suit":sid,"oxygen":oid,"locker_rect":locker.attrib["rect"]})

OUTDIR.mkdir(parents=True, exist_ok=True)
xml=ET.tostring(root,encoding="utf-8",xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0) as gz:
        gz.write(xml)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R39 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R39.sub" />\n'
    '</contentpackage>\n',encoding="utf-8")
sha=hashlib.sha256(OUT.read_bytes()).hexdigest()
print(json.dumps({"sha256":sha,"size":OUT.stat().st_size,"filled_lockers":len(created),"created":created},ensure_ascii=True,indent=2))
