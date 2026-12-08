"""Read native Character/RandomEvents file registrations and stable anonymous event IDs."""
import hashlib
from pathlib import Path
import re
from xml.etree import ElementTree as ET

BT="2518816103"
PRODUCTION="events/randommissionevents.xml"
SPECIES={"watcherold","charybdisdol","watcher","charybdis","watcherwanderer","yellowboy_hatchling"}
CONTROL_SPECIES={"crawler","mudraptor","hammerhead"}

def sha(path):
    with Path(path).open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def tag(node):
    return node.tag.rsplit("}",1)[-1].casefold()

def attrs(node):
    return {k.casefold():v for k,v in node.attrib.items()}

def actual(root, relative):
    folder=root
    for piece in str(relative).replace("\\","/").split("/"):
        if not piece or piece in (".","..") or not folder.is_dir():
            raise ValueError("unsafe or missing declared relative path")
        direct=folder/piece
        if direct.exists(): folder=direct
        else:
            matches=[p for p in folder.iterdir() if p.name.casefold()==piece.casefold()]
            if len(matches)!=1: raise ValueError("unresolved or ambiguous declared path")
            folder=matches[0]
    if not folder.is_file() or not folder.resolve().is_relative_to(root.resolve()):
        raise ValueError("declared file escaped package")
    return folder

def scan(server, manifest, owner):
    root=ET.parse(manifest).getroot()
    moddir=manifest.parent
    if owner=="Vanilla": moddir=server
    receipt={"identity":owner,"name":attrs(root).get("name"),"manifest_sha256":sha(manifest),
             "declared_character_files":0,"registered_target_files":[],"unresolved_character_paths":[],
             "production_events":[],"other_canonical_event_references":[],"vanilla_control_candidates":[]}
    def visit(n, conditional=False):
        for e in n:
            t=tag(e)
            rule=conditional or t in {"conditional","conditionalpackage"} or any(tag(x)=="conditional" for x in e)
            if t not in {"character","randomevents","eventset","eventsets"}:
                if len(e): visit(e,rule)
                continue
            raw=attrs(e).get("file","").replace("\\","/")
            rel=raw.replace("%ModDir%/","",1) if raw.startswith("%ModDir%/") else raw
            special=owner==BT and rel.casefold()==PRODUCTION and t!="character"
            other_sources=owner==BT and rel.casefold()=="events/randomcampaignevents.xml" and t!="character"
            control_source=owner=="Vanilla" and t in {"randomevents","eventsets"}
            if t!="character" and not special and not other_sources and not control_source: continue
            if t=="character": receipt["declared_character_files"]+=1
            try: f=actual(moddir,rel); doc=ET.parse(f).getroot()
            except (ValueError,OSError,ET.ParseError) as exc:
                if special or other_sources: raise
                receipt["unresolved_character_paths"].append({"file":rel,"conditional":rule,"reason":type(exc).__name__})
                continue
            if special:
                ph=sha(f)
                receipt["production_event_file_sha256"]=ph
                receipt["production_events"]=events(doc,attrs(root).get("name",""),"LocalMods/"+BT+"/"+rel,ph)
            if other_sources:
                ph=sha(f)
                receipt["other_canonical_event_references"]=events(doc,attrs(root).get("name",""),"LocalMods/"+BT+"/"+rel,ph)
                receipt["canonical_campaign_event_sha256"]=ph
            if control_source:
                for row in events(doc,attrs(root).get("name",""),rel,sha(f),CONTROL_SPECIES):
                    if row["native_identifier"] and "/" not in row["native_identifier"] and "abyss" not in str(row["spec"]).casefold():
                        row["source_file"]=rel
                        receipt["vanilla_control_candidates"].append(row)
            if t=="character":
                declarations=[doc] if tag(doc)!="override" else list(doc)
                ids={attrs(x).get(k,"").casefold() for x in declarations for k in ("speciesname","name","identifier")}
                hits=sorted((ids|{f.stem.casefold()})&SPECIES)
                if hits:
                    receipt["registered_target_files"].append({"xml_path":rel,"sha256":sha(f),"root_declared_names":sorted(ids&SPECIES),
                          "filename_match":f.stem.casefold() if f.stem.casefold() in SPECIES else None,
                          "conditional":rule})
    visit(root)
    return receipt

def events(doc,package,rawpath,ph,wanted=SPECIES):
    result=[]
    def visit(n, digits=(), parent=None):
        key=attrs(n).get("identifier")
        if tag(n)=="eventset":
            if not key:
                key=(parent+f"-{digits[-1]}") if parent is not None else (package+"-"+rawpath+"".join(f"-{i}" for i in digits))
            parent=key
        if tag(n)=="monsterevent":
            a=attrs(n); species=a.get("characterfile","").casefold()
            if species in wanted:
                native=key or (parent+f"-{digits[-1]}" if parent and digits else None)
                result.append({"source_file_sha256":ph,"xml_index":list(digits),"source_file":rawpath,"parent_event_set_identifier":parent,
                               "native_identifier":native,"source_species":species, "spec":{k:v for k,v in a.items() if k in {
                                   "amount","minamount","maxamount","maxamountperlevel","spawntype","spawndeep","spawnpositiontype","spawnposition","spawnprobability",
                                   "probability","spawnpointtag","spawndistance","delay","resettime"}}})
        for i,e in enumerate(n): visit(e,(*digits,i),parent)
    visit(doc)
    return result

def wire_target(rows,species):
    hits=[e for e in rows if e["source_species"]==species and e["native_identifier"]]
    # Prefer shallow path-independent IDs ordered by known native placement.
    hits.sort(key=lambda e:("/" in e["native_identifier"],"abyss" in str(e["spec"]).casefold(),e["xml_index"]))
    return hits[0] if hits else None
