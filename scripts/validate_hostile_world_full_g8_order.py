#!/usr/bin/env python3
"""Validate the frozen hostile+world+fleet/military G8 profile order contract."""
from __future__ import annotations
import argparse,hashlib,json,pathlib,re,xml.etree.ElementTree as ET

REQ_WORKSHOP={
    "2559634234":"LuaCsForBarotrauma",
    "3848036735":"Performance & Anti-Rubberband",
    "3621263586":"Shadow Culling",
    "3623124595":"Enhanced Loading",
    "2811300302":"BetterFabricatorUI",
    "3783463427":"Item detail UI",
    "3745737955":"Astrobiology",
    "2518816103":"Barotraumatic",
    "3073925793":"Barotraumatic CN",
    "2184257427":"New Wrecks",
    "2544952900":"ADV Beacon",
    "2764968387":"Enhanced Armaments",
    "3736991687":"Enhanced Armaments CN",
    "2976013863":"FFE",
    "3516482057":"Tidebreaker",
    "3341377109":"SAFS",
    "2964069479":"AdvancedArmor",
    "2895083880":"Ssparky Gunnery",
    "3732248096":"Ammo Storage",
    "2852411866":"T.S.M MISSIONS",
    "3822006749":"Kubek",
    "3790825866":"Enhanced Pirates source",
    "3810623890":"Adaptive Europa source",
    "3850067179":"Bastion",
    "3116931023":"D-15",
    "3330701878":"Sea Nocturne",
    "2911269447":"Singularity",
    "3744659028":"Sea Shark",
}
REQ_LOCAL={
    "QYZ Barotraumatic CN Delta 1.0.282",
    "QYZ New Wrecks CN Runtime 1.0",
    "QYZ ADV Beacon CN Runtime 1.4",
    "QYZ EA CN Delta 1.45",
    "QYZ FFE CN Delta 1.6.12",
    "QYZ Tidebreaker CN Delta 1.0.59",
    "QYZ SAFS Hide Effect Fix 1.15.34.1",
    "QYZ AdvancedArmor Repair Tag Bridge 1.15.34.1",
    "QYZ Taurus CN Local",
    "QYZ Red Morning T CN Local",
    "QYZ DTV-N CN Local",
    "QYZ Hostile Military Bridge V1",
}
# Each edge is prerequisite -> dependent/support.
EDGES=[
    ("W:2559634234","L:QYZ New Wrecks CN Runtime 1.0"),
    ("W:2184257427","L:QYZ New Wrecks CN Runtime 1.0"),
    ("W:2559634234","L:QYZ ADV Beacon CN Runtime 1.4"),
    ("W:2544952900","L:QYZ ADV Beacon CN Runtime 1.4"),
    ("W:2518816103","L:QYZ Barotraumatic CN Delta 1.0.282"),
    ("W:3073925793","L:QYZ Barotraumatic CN Delta 1.0.282"),
    ("W:2764968387","L:QYZ EA CN Delta 1.45"),
    ("W:3736991687","L:QYZ EA CN Delta 1.45"),
    ("W:2976013863","L:QYZ FFE CN Delta 1.6.12"),
    ("W:2764968387","L:QYZ FFE CN Delta 1.6.12"),
    ("W:3516482057","L:QYZ Tidebreaker CN Delta 1.0.59"),
    ("W:3341377109","L:QYZ SAFS Hide Effect Fix 1.15.34.1"),
    ("W:3822006749","W:3790825866"),
    ("W:3790825866","W:3810623890"),
    ("W:3790825866","L:QYZ Hostile Military Bridge V1"),
    ("W:2764968387","L:QYZ Hostile Military Bridge V1"),
    ("W:2976013863","L:QYZ Hostile Military Bridge V1"),
    ("W:3516482057","L:QYZ Hostile Military Bridge V1"),
]
FORBIDDEN=re.compile(
    r"(?:\bprobe\b|test[-_ ]?only|fake[-_ ]?client|force[-_ ]?bind|debug[-_ ]?only|"
    r"qyz[_ -]?(?:ep|adaptive).*g4.*probe)",
    re.I,
)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("profile",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path)
    ap.add_argument(
        "--patched-hostile-local",
        action="append",default=[],
        help="Optional exact local package names that materialize patched EP/Adaptive; source Workshop roots remain identity anchors."
    )
    a=ap.parse_args()
    root=ET.parse(a.profile).getroot()
    rows=[]
    seen={}
    errors=[]
    warnings=[]
    for idx,e in enumerate(list(root)):
        tag=e.tag.split("}")[-1]
        if tag=="Vanilla":
            key="VANILLA"
            name="Vanilla"
        elif tag=="Workshop":
            wid=(e.attrib.get("id") or "").strip()
            name=(e.attrib.get("name") or "").strip()
            key=f"W:{wid}"
            if not wid: errors.append(f"Workshop row {idx} has no id")
        elif tag=="Local":
            name=(e.attrib.get("name") or "").strip()
            key=f"L:{name}"
            if not name: errors.append(f"Local row {idx} has no name")
        else:
            warnings.append(f"unknown row tag {tag} at {idx}")
            continue
        rows.append({"index":idx,"tag":tag,"key":key,"name":name})
        if key in seen:
            errors.append(f"duplicate {key}: rows {seen[key]} and {idx}")
        else:
            seen[key]=idx
        if FORBIDDEN.search(name):
            errors.append(f"test/debug payload forbidden in G8: {name}")

    if not rows or rows[0]["key"]!="VANILLA":
        errors.append("Vanilla must be first")

    for wid,label in REQ_WORKSHOP.items():
        if f"W:{wid}" not in seen:
            errors.append(f"missing required Workshop {wid} ({label})")
    for name in sorted(REQ_LOCAL):
        if f"L:{name}" not in seen:
            errors.append(f"missing required Local {name}")

    for before,after in EDGES:
        if before in seen and after in seen and seen[before]>=seen[after]:
            errors.append(f"order violation: {before} must be before {after}")

    # Patched hostile materializations are allowed as extra Local packages, but
    # if named on the command line they are required to live after the source
    # package they transform and before the next ownership layer/bridge.
    patched=[x.strip() for x in a.patched_hostile_local if x.strip()]
    for name in patched:
        key=f"L:{name}"
        if key not in seen:
            errors.append(f"declared patched hostile local is missing: {name}")
    ep_local=[x for x in patched if "pirate" in x.lower() or "ep" in x.lower()]
    ae_local=[x for x in patched if "adaptive" in x.lower() or "raider" in x.lower()]
    for name in ep_local:
        if f"W:3790825866" in seen and seen[f"W:3790825866"]>=seen[f"L:{name}"]:
            errors.append(f"patched EP materialization must follow EP source: {name}")
        if f"W:3810623890" in seen and seen[f"L:{name}"]>=seen[f"W:3810623890"]:
            errors.append(f"patched EP materialization must precede Adaptive source: {name}")
    for name in ae_local:
        if f"W:3810623890" in seen and seen[f"W:3810623890"]>=seen[f"L:{name}"]:
            errors.append(f"patched Adaptive materialization must follow Adaptive source: {name}")
        bridge="L:QYZ Hostile Military Bridge V1"
        if bridge in seen and seen[f"L:{name}"]>=seen[bridge]:
            errors.append(f"patched Adaptive materialization must precede hostile bridge: {name}")

    rec={
        "schema":"qyz.hostile-world-full-g8-order-validation.v1",
        "profile":str(a.profile),
        "profile_name":root.attrib.get("name",""),
        "profile_sha256":hashlib.sha256(a.profile.read_bytes()).hexdigest(),
        "rows":rows,
        "required_workshop_count":len(REQ_WORKSHOP),
        "required_local_count":len(REQ_LOCAL),
        "edge_count":len(EDGES),
        "patched_hostile_local":patched,
        "warnings":warnings,
        "errors":errors,
        "pass":not errors,
    }
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True)
        a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))
    if errors: raise SystemExit(2)

if __name__=="__main__":
    main()
