from __future__ import annotations
import gzip,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R63_RUNTIME\QYZ-OMEGA-RUNTIME_R63.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R64_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R64.sub"
EXPECTED="712a10a2ad21b67ce5696c048fda4d1efd15fac7430273a1afdaa08bdf17d1f8"
CUT_WIRES={"2340","2356","2372"}

raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)

items={e.attrib.get("ID"):e for e in root.iter("Item") if e.attrib.get("ID")}
for wid in CUT_WIRES: assert wid in items and items[wid].attrib.get("identifier")=="bluewire"

refs_before=[]
for item in items.values():
    iid=item.attrib["ID"]
    for cp in item.findall("ConnectionPanel"):
        for port in cp:
            for link in list(port.findall("link")):
                if link.attrib.get("w") in CUT_WIRES:
                    refs_before.append((link.attrib["w"],iid,item.attrib.get("identifier"),port.tag,port.attrib.get("name"),link.attrib.get("i")))
assert len(refs_before)==6,refs_before

# Remove only the three automatic OR->hatch set_state electrical connections.
removed=[]
for item in items.values():
    iid=item.attrib["ID"]
    for cp in item.findall("ConnectionPanel"):
        for port in cp:
            for link in list(port.findall("link")):
                if link.attrib.get("w") in CUT_WIRES:
                    removed.append((link.attrib["w"],iid,item.attrib.get("identifier"),port.tag,port.attrib.get("name"),link.attrib.get("i")))
                    port.remove(link)

# Remove the now-unconnected wire items themselves; keep sensors and OR components intact.
for wid in CUT_WIRES:
    root.remove(items[wid])

assert sorted(removed)==sorted(refs_before)
assert len(removed)==6

# Verify the three hatches still exist, are standard integrated-button hatches,
# and remain linked to their physical Gaps.
for iid,gid in [("1385","1853"),("1394","1857"),("1403","1861")]:
    it=next(e for e in root.iter("Item") if e.attrib.get("ID")==iid)
    assert it.attrib.get("identifier")=="descendanthatchwbuttons"
    assert it.attrib.get("linked")==gid
    cp=it.find("ConnectionPanel"); assert cp is not None
    ss=next(p for p in cp if p.tag=="input" and p.attrib.get("name")=="set_state")
    assert len(ss.findall("link"))==0

# Ensure source sensor wires remain, so only auto-open output was cut.
remaining_ids={e.attrib.get("ID") for e in root.iter("Item") if e.attrib.get("ID")}
for wid in ["2339","2355","2371"]: assert wid in remaining_ids
for wid in CUT_WIRES: assert wid not in remaining_ids

root.set("name","乾元·极 [R64 MANUAL HATCH]")
root.set("description",root.attrib.get("description","")+
" | R64: retain R63 D5 non-transit topology and disconnect only the three motion-sensor OR outputs that continuously drove D4-D5 hatch set_state. "
"The standard Descendant hatch integrated buttons, physical gaps, AI path portals and service access remain intact; AI should open a hatch only when actually traversing it instead of triggering floor openings while walking across D4.")

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
'<?xml version="1.0" encoding="utf-8"?>\n'
'<contentpackage name="QYZ OMEGA R64 Runtime" corepackage="false" modversion="R64" gameversion="1.15.38.1">'
'<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R64.sub" />'
'</contentpackage>\n',encoding="utf-8")
print("READY_SCRIPT_RESULT",DST)
print("parent_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("removed_refs",removed)
print("removed_wire_items",sorted(CUT_WIRES))
