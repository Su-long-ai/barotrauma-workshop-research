#!/usr/bin/env python3
from __future__ import annotations
import argparse,collections,json,pathlib,re,xml.etree.ElementTree as ET

KEYS={
    "identifier","commonness","additive","selectalways","campaign","chooserandom",
    "eventcount","setcount","leveltype","biome","biomeidentifier","locationtype",
    "mindistancetraveled","minmissiontime","minintensity","maxintensity",
    "allowatstart","ignorecooldown","ignoreintensity","onceperlevel",
    "perruin","percave","perwreck","disableinhuntinggrounds","probability",
    "characterfile","speciesname","identifier","amount","minamount","maxamount"
}
def lname(tag): return str(tag).split("}")[-1]
def rel(root,v):
    v=re.sub(r"^%ModDir%[\\/]?","",v,flags=re.I).replace("\\","/")
    return root/pathlib.PurePosixPath(v)
def attrs(node):
    return {str(k).lower():str(v) for k,v in node.attrib.items()
            if str(k).lower() in KEYS}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    fl=ET.parse(a.root/"filelist.xml").getroot()

    species={}
    event_files=[]
    for e in fl.iter():
        fp=e.attrib.get("file","")
        if not fp: continue
        p=rel(a.root,fp)
        tag=lname(e.tag).lower()
        if tag=="character" and p.exists():
            try:r=ET.parse(p).getroot()
            except Exception:continue
            at={str(k).lower():str(v) for k,v in r.attrib.items()}
            sp=at.get("speciesname","").strip()
            if sp: species[sp.lower()]={"species":sp,"file":p.relative_to(a.root).as_posix()}
        if tag=="randomevents" and p.exists():
            event_files.append(p)

    roots=[];monster_rows=[];scripted_rows=[];all_sets=[]
    def walk(node,file,chain):
        tag=lname(node.tag); low=tag.lower(); at=attrs(node)
        next_chain=chain
        if low=="eventset":
            row={"file":file,"depth":len(chain),"attrs":at}
            all_sets.append(row)
            next_chain=chain+[row]
            if not chain: roots.append(row)
        if low=="monsterevent":
            refs=[]
            for key in ("characterfile","speciesname"):
                v=at.get(key,"").strip()
                if v:refs.append({"attribute":key,"value":v,
                                  "is_bt_species":v.lower() in species})
            monster_rows.append({"file":file,"attrs":at,"refs":refs,
                                 "eventset_chain":[x["attrs"] for x in chain]})
        elif low=="scriptedevent":
            # ScriptedEvent is the deterministic G4 surface. Preserve only compact,
            # semantic subtree facts: referenced BT species and descendant action tags.
            # This avoids storing the entire Workshop XML while letting the runtime gate
            # choose a real authored event instead of guessing from an identifier.
            scripted_species=[]
            action_tags=[]
            for d in node.iter():
                dl=d.tag.split("}")[-1].lower()
                if d is not node and dl not in action_tags:
                    action_tags.append(dl)
                for key,val in d.attrib.items():
                    vv=str(val).strip()
                    if vv and vv.lower() in species:
                        hit={"tag":dl,"attribute":str(key).lower(),"value":vv}
                        if hit not in scripted_species:
                            scripted_species.append(hit)
            scripted_rows.append({"file":file,"attrs":at,
                                  "eventset_chain":[x["attrs"] for x in chain],
                                  "bt_species_refs":scripted_species,
                                  "action_tags":action_tags[:80]})
        for c in list(node): walk(c,file,next_chain)

    parse_errors=[]
    for p in event_files:
        try:xr=ET.parse(p).getroot()
        except Exception as e:
            parse_errors.append({"file":p.relative_to(a.root).as_posix(),"error":repr(e)})
            continue
        walk(xr,p.relative_to(a.root).as_posix(),[])

    bt_monsters=[x for x in monster_rows if any(r["is_bt_species"] for r in x["refs"])]
    root_counter=collections.Counter()
    for x in bt_monsters:
        chain=x["eventset_chain"]
        rid=(chain[0].get("identifier") if chain else None) or "(no-root-id)"
        root_counter[rid]+=1
    report={
        "schema":"qyz.hostile.barotraumatic.event-structure.v1",
        "workshop_id":"2518816103",
        "event_files":[p.relative_to(a.root).as_posix() for p in event_files],
        "event_file_count":len(event_files),
        "defined_species_count":len(species),
        "eventset_count":len(all_sets),
        "top_level_eventsets":roots,
        "monster_event_count":len(monster_rows),
        "bt_species_monster_event_count":len(bt_monsters),
        "bt_species_monster_events":bt_monsters,
        "bt_monster_events_by_root":dict(root_counter.most_common()),
        "scripted_event_count":len(scripted_rows),
        "scripted_events":scripted_rows,
        "parse_errors":parse_errors,
        "pass":not parse_errors and bool(event_files) and bool(roots)
    }
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "schema":report["schema"],"event_file_count":report["event_file_count"],
        "defined_species_count":report["defined_species_count"],
        "eventset_count":report["eventset_count"],
        "top_level_eventsets":report["top_level_eventsets"],
        "monster_event_count":report["monster_event_count"],
        "bt_species_monster_event_count":report["bt_species_monster_event_count"],
        "bt_monster_events_by_root":report["bt_monster_events_by_root"],
        "parse_errors":report["parse_errors"],"pass":report["pass"]
    },ensure_ascii=True,indent=2))
    if not report["pass"]: raise SystemExit(2)

if __name__=="__main__": main()
