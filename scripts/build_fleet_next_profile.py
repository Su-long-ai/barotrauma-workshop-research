#!/usr/bin/env python3
import argparse,json,pathlib,xml.etree.ElementTree as ET

def tn(tag): return str(tag).split("}")[-1]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--base",default="global_compat/generated/CORE.xml")
    ap.add_argument("--spec",default="global_compat/fleet_next/FLEET_NEXT_SPEC_V1.json")
    ap.add_argument("--out",default="global_compat/fleet_next/FLEET_NEXT.xml")
    a=ap.parse_args()
    base=pathlib.Path(a.base);spec=json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    root=ET.parse(base).getroot()
    root.set("name","QYZ Global Compat FLEET_NEXT")
    existing={e.attrib.get("id") for e in list(root) if tn(e.tag)=="Workshop"}
    insert_at=next((i for i,e in enumerate(list(root)) if tn(e.tag)=="Local"),len(list(root)))
    for rec in spec["additions"]:
        if rec["id"] in existing: continue
        root.insert(insert_at,ET.Element("Workshop",{"id":rec["id"],"name":rec["name"]}))
        insert_at+=1; existing.add(rec["id"])
    existing_local={e.attrib.get("name") for e in list(root) if tn(e.tag)=="Local"}
    for rec in spec.get("local_support",[]):
        name=rec["name"]
        if name in existing_local: continue
        root.append(ET.Element("Local",{"name":name}))
        existing_local.add(name)
    tree=ET.ElementTree(root);ET.indent(tree,space="  ")
    out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    tree.write(out,encoding="utf-8",xml_declaration=True)
    print(json.dumps({"out":str(out),"workshop_count":sum(tn(e.tag)=="Workshop" for e in root),
                      "vessels":spec["vessels"]},ensure_ascii=False))
if __name__=="__main__": main()
