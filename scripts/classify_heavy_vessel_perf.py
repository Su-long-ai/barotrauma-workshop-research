#!/usr/bin/env python3
from __future__ import annotations
import argparse, gzip, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET

ITEM_THRESHOLD=3000
WIRE_THRESHOLD=1500
LOGIC_THRESHOLD=500

LOGIC_TAGS={
    "MemoryComponent","OscillatorComponent","SignalCheckComponent","AndComponent","OrComponent",
    "XorComponent","NotComponent","GreaterComponent","LessComponent","EqualsComponent",
    "AdderComponent","SubtractComponent","MultiplyComponent","DivideComponent","ModuloComponent",
    "DelayComponent","RegExFindComponent","RegexFindComponent","ColorComponent","FunctionComponent",
    "ConcatComponent","WifiComponent","RelayComponent","Controller",
}

def classify(path: Path):
    raw=path.read_bytes()
    xml=gzip.decompress(raw)
    root=ET.fromstring(xml)
    items=sum(1 for e in root.iter() if e.tag.split("}")[-1]=="Item")
    wires=sum(1 for e in root.iter() if e.tag.split("}")[-1]=="Wire")
    logic=sum(1 for e in root.iter() if e.tag.split("}")[-1] in LOGIC_TAGS)
    reasons=[]
    if items>=ITEM_THRESHOLD: reasons.append(f"ITEMS>={ITEM_THRESHOLD}")
    if wires>=WIRE_THRESHOLD: reasons.append(f"WIRES>={WIRE_THRESHOLD}")
    if logic>=LOGIC_THRESHOLD: reasons.append(f"LOGIC>={LOGIC_THRESHOLD}")
    return {
        "schema":"qyz.performance.sp1-static-classification.v1",
        "submarine_file":str(path),
        "item_count":items,
        "wire_count":wires,
        "logic_component_count":logic,
        "thresholds":{"items":ITEM_THRESHOLD,"wires":WIRE_THRESHOLD,"logic_components":LOGIC_THRESHOLD},
        "sp1_required":bool(reasons),
        "reasons":reasons,
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("submarine",type=Path)
    ap.add_argument("--out",type=Path)
    a=ap.parse_args()
    try: out=classify(a.submarine)
    except Exception as e:
        print(json.dumps({"status":"FAIL","error":repr(e)}))
        return 2
    text=json.dumps(out,ensure_ascii=False,indent=2)
    if a.out:
        a.out.parent.mkdir(parents=True,exist_ok=True)
        a.out.write_text(text+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=True,indent=2))
    return 0
if __name__=="__main__": sys.exit(main())
