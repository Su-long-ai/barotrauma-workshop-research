import gzip, xml.etree.ElementTree as ET, hashlib
from pathlib import Path
SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R47_RUNTIME\QYZ-OMEGA_RUNTIME_R47.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R48_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA_RUNTIME_R48.sub"
HATCH_TO_OUTWIRE={
    1382:2328,1383:2332,1384:2336,1385:2340,
    1391:2344,1392:2348,1393:2352,1394:2356,
    1400:2360,1401:2364,1402:2368,1403:2372,
}
raw=SRC.read_bytes(); gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)
root.attrib["name"]=root.attrib.get("name","").replace("R47","R48")
root.attrib["description"]=(root.attrib.get("description","")+
 " | R48: disconnected motion-sensor auto-open outputs on 12 main-shaft hatches; manual buttons and AI gap/door bindings retained.").strip(" |")
def byid(i): return next((x for x in root.iter() if x.attrib.get("ID")==str(i)),None)
parent={c:p for p in root.iter() for c in p}
changes=[]
for hid,wid in HATCH_TO_OUTWIRE.items():
 h=byid(hid)
 if h is None: raise RuntimeError(f"missing hatch {hid}")
 # hatch endpoint
 n=0
 for cp in h.findall("ConnectionPanel"):
  for port in cp:
   if port.attrib.get("name")=="set_state":
    for l in list(port.findall("link")):
     if l.attrib.get("w")==str(wid): port.remove(l); n+=1
 if n!=1: raise RuntimeError(f"hatch {hid} wire {wid} endpoint count {n}")
 # other endpoint
 n2=0
 for item in root.iter("Item"):
  if item is h: continue
  for cp in item.findall("ConnectionPanel"):
   for port in cp:
    for l in list(port.findall("link")):
     if l.attrib.get("w")==str(wid): port.remove(l); n2+=1
 if n2!=1: raise RuntimeError(f"source wire {wid} endpoint count {n2}")
 w=byid(wid)
 if w is None or w not in parent: raise RuntimeError(f"missing wire item {wid}")
 parent[w].remove(w)
 changes.append((hid,wid))
out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,compresslevel=9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
'<?xml version="1.0" encoding="utf-8"?>\n'
'<contentpackage name="QYZ OMEGA R48 RUNTIME" corepackage="false" modversion="R48" gameversion="1.15.38.1">\n'
'  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R48.sub" />\n'
'</contentpackage>\n',encoding="utf-8")
vraw=DST.read_bytes(); v=ET.fromstring(gzip.decompress(vraw) if vraw[:2]==b"\x1f\x8b" else vraw)
for hid,wid in HATCH_TO_OUTWIRE.items():
 assert next((x for x in v.iter() if x.attrib.get("ID")==str(wid)),None) is None
 hh=next(x for x in v.iter("Item") if x.attrib.get("ID")==str(hid))
 assert hh.find("Door") is not None
 assert hh.attrib.get("linked")
 assert not any(l.attrib.get("w")==str(wid) for l in hh.iter("link"))
print("READY_SCRIPT_RESULT",DST)
print("changes",len(changes),changes)
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
