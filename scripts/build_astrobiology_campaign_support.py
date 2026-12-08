#!/usr/bin/env python3
"""Build a standalone Override support package for Astrobiology campaign fauna."""
from __future__ import annotations
import argparse,copy,hashlib,json,pathlib,re,xml.etree.ElementTree as ET

TARGET="astrobiology_fauna_additive_master"
PKG_NAME="QYZ Astrobiology Campaign Event Fix 1.15.34.1"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    fl=ET.parse(a.source/"filelist.xml").getroot()

    source_file=None
    source_root=None
    target=None
    for e in fl.iter():
        fp=e.attrib.get("file","")
        if not fp.lower().endswith(".xml"): continue
        rel=re.sub(r"^%ModDir%[\\/]?","",fp,flags=re.I).replace("\\","/")
        p=a.source/pathlib.PurePosixPath(rel)
        if not p.exists(): continue
        try: xr=ET.parse(p).getroot()
        except Exception: continue
        hits=[n for n in xr.iter() if n.tag.split("}")[-1].lower()=="eventset" and
              str(n.attrib.get("identifier","")).lower()==TARGET]
        if hits:
            if source_file is not None:
                raise SystemExit("target EventSet appears in multiple files")
            if len(hits)!=1: raise SystemExit(f"target count in {p}: {len(hits)}")
            source_file=p;source_root=xr;target=hits[0]
    if source_file is None or target is None:
        raise SystemExit("Astrobiology master EventSet not found")

    before_attrs={str(k).lower():str(v) for k,v in target.attrib.items()}
    if before_attrs.get("campaign","").lower()=="true":
        rec={
            "schema":"qyz.world.astrobiology.campaign-support-build.v1",
            "package_name":PKG_NAME,
            "target_game":"1.15.34.1",
            "source_workshop_id":"3745737955",
            "source_file":source_file.relative_to(a.source).as_posix(),
            "target_identifier":TARGET,
            "source_attrs":before_attrs,
            "support_required":False,
            "upstream_fixed":True,
            "reason":"Current Workshop master EventSet already declares campaign=true.",
            "pass":True,
        }
        a.report.parent.mkdir(parents=True,exist_ok=True)
        a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
        print(json.dumps(rec,ensure_ascii=False,indent=2))
        return
    if before_attrs.get("additive","").lower()!="true" or before_attrs.get("selectalways","").lower()!="true":
        raise SystemExit(f"target semantic drift: {before_attrs}")

    patched=copy.deepcopy(target)
    patched.set("campaign","true")
    override=ET.Element("Override")
    override.append(patched)

    a.out.mkdir(parents=True,exist_ok=True)
    events=a.out/"AstrobiologyEventsOverride.xml"
    tree=ET.ElementTree(override);ET.indent(tree,space="  ")
    tree.write(events,encoding="utf-8",xml_declaration=True)

    filelist=a.out/"filelist.xml"
    cp=ET.Element("contentpackage",{
        "name":PKG_NAME,"modversion":"1.0.0","corepackage":"False","gameversion":"1.15.34.1"
    })
    ET.SubElement(cp,"Dependency",{
        "identifier":"astrobiology","names":"Astrobiology","ids":"3745737955",
        "SteamAppIds":"","isoptional":"False","order":"Below"
    })
    ET.SubElement(cp,"RandomEvents",{"file":"%ModDir%/AstrobiologyEventsOverride.xml"})
    ft=ET.ElementTree(cp);ET.indent(ft,space="  ")
    ft.write(filelist,encoding="utf-8",xml_declaration=True)

    # Self-check that exactly one complete overriding master exists.
    rr=ET.parse(events).getroot()
    children=list(rr)
    ok=(rr.tag.lower()=="override" and len(children)==1 and
        children[0].tag.split("}")[-1].lower()=="eventset" and
        str(children[0].attrib.get("identifier","")).lower()==TARGET and
        str(children[0].attrib.get("campaign","")).lower()=="true")
    source_bytes=source_file.read_bytes()
    rec={
        "schema":"qyz.world.astrobiology.campaign-support-build.v1",
        "package_name":PKG_NAME,
        "target_game":"1.15.34.1",
        "source_workshop_id":"3745737955",
        "source_file":source_file.relative_to(a.source).as_posix(),
        "source_file_sha256":hashlib.sha256(source_bytes).hexdigest(),
        "target_identifier":TARGET,
        "source_attrs":before_attrs,
        "patched_attrs":{str(k).lower():str(v) for k,v in children[0].attrib.items()},
        "override_tree_sha256":hashlib.sha256(events.read_bytes()).hexdigest(),
        "filelist_sha256":hashlib.sha256(filelist.read_bytes()).hexdigest(),
        "pass":ok,
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))
    if not ok: raise SystemExit(2)

if __name__=="__main__":
    main()
