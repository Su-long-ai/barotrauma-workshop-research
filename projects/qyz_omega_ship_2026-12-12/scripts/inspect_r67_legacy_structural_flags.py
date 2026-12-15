#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,pathlib,sys,xml.etree.ElementTree as ET

if len(sys.argv)<5:
    raise SystemExit("usage: inspect_legacy_flags.py <r38.sub> <r41.sub> <r65c.sub> <r67.sub> [out]")
paths=[pathlib.Path(x) for x in sys.argv[1:5]]
out=pathlib.Path(sys.argv[5]) if len(sys.argv)>5 else pathlib.Path("LEGACY_FLAGS.json")
labels=["R38","R41","R65C","R67"]

def root(p):
    raw=p.read_bytes()
    return ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

def top_by_id(r):
    return {e.attrib["ID"]:e for e in list(r) if e.attrib.get("ID")}

def find_wire_endpoints(r,wid):
    rows=[]
    for e in list(r):
        if e.tag!="Item": continue
        cp=e.find("ConnectionPanel")
        if cp is None: continue
        for port in list(cp):
            for lk in port.findall("link"):
                if lk.attrib.get("w")==wid:
                    rows.append({
                        "item_id":e.attrib.get("ID"),
                        "identifier":e.attrib.get("identifier"),
                        "port_tag":port.tag,
                        "port_name":port.attrib.get("name"),
                        "link_attrib":dict(lk.attrib),
                    })
    return rows

report={}
for lab,p in zip(labels,paths):
    r=root(p); by=top_by_id(r)
    wire=by.get("2126"); hull=by.get("452")
    report[lab]={
      "wire_2126": {
        "present":wire is not None,
        "item_attrib":dict(wire.attrib) if wire is not None else None,
        "wire_component":dict(wire.find("Wire").attrib) if wire is not None and wire.find("Wire") is not None else None,
        "endpoints":find_wire_endpoints(r,"2126"),
        "xml":ET.tostring(wire,encoding="unicode") if wire is not None else None,
      },
      "hull_452": {
        "present":hull is not None,
        "attrib":dict(hull.attrib) if hull is not None else None,
        "xml":ET.tostring(hull,encoding="unicode") if hull is not None else None,
      }
    }

# Explicitly show whether flags predate the current candidate.
report["summary"]={
  "wire_2126_identical_r65c_r67": report["R65C"]["wire_2126"]["xml"]==report["R67"]["wire_2126"]["xml"],
  "hull_452_identical_r65c_r67": report["R65C"]["hull_452"]["xml"]==report["R67"]["hull_452"]["xml"],
  "wire_2126_present_r38":report["R38"]["wire_2126"]["present"],
  "hull_452_present_r38":report["R38"]["hull_452"]["present"],
}
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
