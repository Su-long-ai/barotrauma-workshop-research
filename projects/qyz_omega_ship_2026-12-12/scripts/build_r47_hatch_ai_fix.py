import gzip, xml.etree.ElementTree as ET, hashlib
from pathlib import Path

SRC = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R45_RUNTIME\QYZ-OMEGA_RUNTIME_R45.sub")
OUTDIR = Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R47_RUNTIME")
DST = OUTDIR / "QYZ-OMEGA_RUNTIME_R47.sub"

# Three main shafts x four inter-deck hatches. Each hatch's set_state is driven by
# motion detector -> OR -> output wire. This makes horizontal walkers open the floor
# under themselves. Keep the hatch/button/AI-door itself; remove only auto-open outputs.
HATCH_TO_OUTWIRE = {
    1382:2328, 1383:2332, 1384:2336, 1385:2340,
    1391:2344, 1392:2348, 1393:2352, 1394:2356,
    1400:2360, 1401:2364, 1402:2368, 1403:2372,
}

raw=SRC.read_bytes()
was_gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if was_gz else raw)
root.attrib["name"]=root.attrib.get("name","").replace("R45","R47")
root.attrib["description"]=(root.attrib.get("description","")+
    " | R47: all 12 main-shaft motion-autopen hatch outputs disconnected; "
    "manual buttons and AI door interaction retained to prevent horizontal AI falls.").strip(" |")

def byid(i):
    return next((x for x in root.iter() if x.attrib.get("ID")==str(i)),None)

parent={c:p for p in root.iter() for c in p}
changes=[]
for hid,wid in HATCH_TO_OUTWIRE.items():
    hatch=byid(hid)
    if hatch is None: raise RuntimeError(f"missing hatch {hid}")
    n=0
    for cp in hatch.findall("ConnectionPanel"):
        for port in cp:
            if port.attrib.get("name")=="set_state":
                for link in list(port.findall("link")):
                    if link.attrib.get("w")==str(wid):
                        port.remove(link); n+=1
    if n!=1: raise RuntimeError(f"hatch {hid} unlink {wid}: {n}")
    # Remove the source endpoint link regardless of source component ID.
    src_n=0
    for item in root.iter("Item"):
        if item is hatch: continue
        for cp in item.findall("ConnectionPanel"):
            for port in cp:
                for link in list(port.findall("link")):
                    if link.attrib.get("w")==str(wid):
                        port.remove(link); src_n+=1
    if src_n!=1: raise RuntimeError(f"source unlink {wid}: {src_n}")
    wire=byid(wid)
    if wire is None or wire not in parent: raise RuntimeError(f"missing wire {wid}")
    parent[wire].remove(wire)
    changes.append((hid,wid))

outxml=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(outxml,compresslevel=9) if was_gz else outxml)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R47 RUNTIME" corepackage="false" '
    'modversion="R47" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R47.sub" />\n'
    '</contentpackage>\n', encoding="utf-8")

vraw=DST.read_bytes()
v=ET.fromstring(gzip.decompress(vraw) if vraw[:2]==b"\x1f\x8b" else vraw)
for hid,wid in HATCH_TO_OUTWIRE.items():
    assert next((x for x in v.iter() if x.attrib.get("ID")==str(wid)),None) is None
    h=next(x for x in v.iter() if x.attrib.get("ID")==str(hid))
    assert not any(l.attrib.get("w")==str(wid) for l in h.iter("link"))
print("BUILT",DST)
print("CHANGES",len(changes),changes)
print("SIZE",DST.stat().st_size)
print("SHA256",hashlib.sha256(DST.read_bytes()).hexdigest())

