#!/usr/bin/env python3
"""Read-only official Workshop event/character provenance; outputs metadata only.

A file declared in filelist is not a prefab until its actual Character XML
provides an engine identity. For a bare MonsterEvent characterfile, the game
tries the active path then species ID, not typo distance or display name.
"""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import dataclass, field
from hashlib import file_digest, sha256
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from xml.parsers import expat

TARGETS = {"watcherold", "charybdisdol"}
BT_ID = "2518816103"
DONOR_ID = "2831987252"
MAIN = "Events/randommissionevents.xml"
ANCESTOR_ATTRS = {
    "identifier", "chooseRandom", "commonness", "probability", "minleveldifficulty",
    "maxleveldifficulty", "leveltype", "biome", "levelgenerationparams", "locationtype",
    "additivetime", "minmissiontime", "triggercooldown", "triggertime",
    "campaignonly", "campaign", "allowatstart", "disableinhuntinggrounds",
}
ANCESTOR_ATTRS = {i.casefold() for i in ANCESTOR_ATTRS}
EVENT_FIELDS = {"characterfile","commonness","probability","amount","minamount","maxamount",
                "spawntype","scatter","spawndistance","delaybetweenspawns","musictype","maxamountperlevel","offset"}
NEAR_SETS = {"watcherold","watcher","legacywatcher","watcherwanderer","charybdisadol","charybdisdol","charybdis",
             "charybdisre","charybdisold","legacycharybdis","charybdis_young","charybdissavage"}
def key(s):
    return s.rsplit("}",1)[-1].casefold()
def attrs(e):
    return {k.casefold():v for k,v in e.attrib.items()}
def hash_path(p):
    with p.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()
def local_norm(raw):
    v=raw.replace("\\","/")
    if v.casefold().startswith("%moddir%/"): v=v[len("%ModDir%/"):]
    pp=PurePosixPath(v)
    if not v or pp.is_absolute() or "\0" in v or ".." in pp.parts or ":" in v:
        raise ValueError("unsafe manifest relative path")
    return pp.as_posix()
def pool_path(root, path):
    path=local_norm(path)
    p=root/path
    if p.is_file() and p.resolve().is_relative_to(root.resolve()) and not p.is_symlink():
        return p,"exact"
    q=root
    for seg in PurePosixPath(path).parts:
        try: matches=[v for v in q.iterdir() if v.name.casefold()==seg.casefold() and not v.is_symlink()]
        except (FileNotFoundError, NotADirectoryError): matches=[]
        if len(matches)!=1:
            return None, "ambiguous_or_missing"
        q=matches[0]
    if q.is_file() and q.resolve().is_relative_to(root.resolve()):
        return q, "case_only_unique"
    return None,"ambiguous_or_missing"
def doc(p):
    b=p.read_bytes()
    if len(b)>16*1024*1024 or b"<!DOCTYPE" in b.upper() or b"<!ENTITY" in b.upper():
        raise ValueError("not an ordinary content XML input")
    return ET.fromstring(b)
def identity(root):
    known = list(root)[:1][0] if key(root.tag)=="override" and len(root) else root
    a=attrs(known)
    # Exact priority follows CharacterPrefab.ParseName (deprecated Name wins).
    return (a.get("name") or a.get("speciesname") or ""), a.get("variantof") or "", a.get("group") or ""

@dataclass
class Registered:
    label: str
    source: Path
    install_root: Path
    rows: list = field(default_factory=list)
    unavailable: list = field(default_factory=list)
    events: list = field(default_factory=list)
    filelist_meta: dict = field(default_factory=dict)
    dependencies: list = field(default_factory=list)
    @classmethod
    def apply(cls,label,source,install_root=None):
        install_root=install_root or source.parent
        r=cls(label,source,install_root)
        m=doc(source)
        r.filelist_meta=attrs(m)
        r.dependencies=[attrs(e) for e in m if key(e.tag)=="dependency"]
        for entry in m:
            kind=key(entry.tag)
            if kind not in {"character", "randomevents"}: continue
            raw=attrs(entry).get("file","")
            p,method=pool_path(install_root,raw)
            if p is None:
                r.unavailable.append({"kind":kind,"declared":raw,"reason":method})
                continue
            rel=p.relative_to(install_root).as_posix()
            if kind=="randomevents":
                r.events.append({"declared":raw,"actual":rel,"sha256":hash_path(p),"resolution":method})
                continue
            try:
                name,variant,group=identity(doc(p))
            except ET.ParseError:
                r.unavailable.append({"kind":kind,"declared":raw,"reason":"character XML parse failure"})
                continue
            if not name:
                r.unavailable.append({"kind":kind,"declared":raw,"reason":"empty engine identity"})
                continue
            r.rows.append({"package":label,"species":name,"variant_of":variant,"group":group,
                           "actual":rel,"declared":raw,"resolution":method,"sha256":hash_path(p)})
        return r
    def summary(self):
        known=set(r["species"].casefold() for r in self.rows)
        return {"label":self.label,"declared_name":self.filelist_meta.get("name"),
                "workshop_id":self.filelist_meta.get("steamworkshopid",""),
                "mod_version":self.filelist_meta.get("modversion",""),
                "game_version":self.filelist_meta.get("gameversion",""),"filelist_sha256":hash_path(self.source),
                "registered_character_files":len(self.rows),"distinct_identifiers":len(known),
                "parsed_character_case_only_paths":sum(r["resolution"]!="exact" for r in self.rows),
                "unavailable_character_or_event_inputs":self.unavailable,
                "registered_event_files":self.events,"filelist_dependencies":self.dependencies,
                "target_definitions":[r for r in self.rows if r["species"].casefold() in TARGETS],
                "near_definitions_for_provenance_not_aliases":[r for r in self.rows if r["species"].casefold() in NEAR_SETS - TARGETS]}

def xpath_rows(source):
    """Metadata/XPath-like anchors + token offsets; no third-party XML copy."""
    raw=source.read_bytes()
    if len(raw)>16*1024*1024 or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("not an ordinary event XML input")
    parser=expat.ParserCreate()
    records=[]; stack=[]
    def enter(name,at):
        a={k.casefold():v for k,v in at.items()}
        nm=key(name)
        idx=1
        all_index=0
        if stack:
            stack[-1]["seen"][nm]+=1
            idx=stack[-1]["seen"][nm]
            all_index=stack[-1]["child_count"]
            stack[-1]["child_count"]+=1
        scope={"type":nm,"n":idx,"all_elements_index_zero_based":all_index,"line":parser.CurrentLineNumber,
               "attrs":{k:a[k] for k in sorted(a.keys() & ANCESTOR_ATTRS)}}
        if nm=="monsterevent":
            char=a.get("characterfile","")
            records.append({"node_line":parser.CurrentLineNumber,"node_offset":parser.CurrentByteIndex,
                            "path":"/"+"/".join([f"{c['scope']['type']}[{c['scope']['n']}]" for c in stack]+[f"{nm}[{idx}]"]),
                            "ancestry":[c["scope"] for c in stack],"all_elements_index_zero_based":all_index,"target":char,
                            "settings":{k:a[k] for k in sorted(a.keys() & EVENT_FIELDS)}})
        stack.append({"scope":scope,"seen":Counter(),"child_count":0})
    def leave(_): stack.pop()
    parser.StartElementHandler=enter
    parser.EndElementHandler=leave
    parser.Parse(raw,True)
    return records

def resolve_target(name, packages):
    # Current two needles are bare identifiers; preserve the independent path branch for other events.
    bare=name.strip()
    exact=[]; species=[]
    for r in packages:
        for e in r.rows:
            if bare == e["actual"] or bare == e["declared"]: exact.append(e)
            if bare.casefold() == e["species"].casefold(): species.append(e)
    return {"runtime_path_matches":exact,"runtime_identifier_matches":species}

def scan(args):
    primary=Registered.apply("BT current",args.bt/"filelist.xml")
    if primary.filelist_meta.get("steamworkshopid") != BT_ID: raise ValueError("wrong current official source identity")
    vanilla=Registered.apply("Vanilla 1.15.34.1",args.vanilla/"Content/ContentPackages/Vanilla.xml",args.vanilla)
    others=[Registered.apply(label,path/"filelist.xml") for label,path in args.provider]
    active=[vanilla,primary]+others
    primary_source=[r for r in primary.events if r["actual"].casefold()==MAIN.casefold()]
    if len(primary_source)!=1: raise ValueError("production mission file is not exactly one active event input")
    raw_events=xpath_rows(args.bt/primary_source[0]["actual"])
    current_targets=[x for x in raw_events if x["target"].casefold() in TARGETS]
    for occurrence_id,e in enumerate(current_targets,1):
        e["id"]=f"BT-ME-{occurrence_id:02d}"
        e["effective_lookup"]=resolve_target(e["target"],active)
    result={"source":"Steam Workshop anonymously downloaded; no third-party package in this report",
            "target_engine":"Barotrauma Dedicated Server 1.15.34.1",
            "active_package_summaries":[s.summary() for s in active],
            "game_mechanism":"MonsterEvent(characterfile): find active CharacterPrefab by file path, otherwise exact species identifier.",
            "primary_production_file":primary_source[0],
            "production_monsterevent_count":len(raw_events),
            "focus_occurrence_counts":dict(Counter(x["target"] for x in current_targets)),
            "focus_occurrences":current_targets,"donor_scope":"not enabled and not promoted"}
    whole=[]
    for registered in primary.events:
        unresolved={}
        totals=Counter()
        for event in xpath_rows(args.bt/registered["actual"]):
            target=event["target"]
            totals["monsterevent"]+=1
            found=resolve_target(target,active)
            if not any(found.values()):
                v=unresolved.setdefault(target.casefold(), {"spellings":set(),"rows":[]})
                v["spellings"].add(target)
                v["rows"].append({"line":event["node_line"],"path":event["path"],
                                   "named_ancestors":[n["attrs"]["identifier"] for n in event["ancestry"] if n["attrs"].get("identifier")]})
        whole.append({"file":registered,"monsterevent_count":totals["monsterevent"],
                      "unresolved_bare_ids":{k:{"spellings":sorted(v["spellings"]),"count":len(v["rows"]),"rows":v["rows"]} for k,v in sorted(unresolved.items())}})
    result["whole_registered_monsterevent_closure_in_declared_input_scope"]=whole
    if args.donor:
        donor=Registered.apply("official deprecated creature pack",args.donor/"filelist.xml")
        if donor.filelist_meta.get("steamworkshopid") != DONOR_ID: raise ValueError("wrong official donor identity")
        result["donor_summary"]=donor.summary()
        old=[]
        for de in donor.events:
            for e in xpath_rows(args.donor/de["actual"]):
                names=[x["attrs"].get("identifier","").casefold() for x in e["ancestry"]]
                related_wastes_older=any(x.startswith("btcwastes") for x in names) and "abyssal_void" in names and "swarm" in names and e["target"].casefold().startswith("charybdis")
                if e["target"].casefold() in TARGETS | {"charybdisadol"} or related_wastes_older:
                    e["source_file"]=de["actual"]
                    old.append(e)
        for e in old: e["lookup_in_donor"] = resolve_target(e["target"],[donor])
        result["donor_related_event_metadata"]=old
        add_now=[(r["species"].casefold(),r) for r in primary.rows]
        in_donor={r["species"].casefold() for r in donor.rows}
        overlap=sorted(set(s for s,_ in add_now)&in_donor)
        result["declared_cross_package_exact_species_collisions"]=len(overlap)
        result["cross_package_exact_species_collision_examples"]=overlap[:20]
        result["deprecated_pack_is_not_a_proven_dependency_or_promotion"]="HOLD"
    return result
def provider(text):
    label,sep,path=text.partition("=")
    if not sep or not label or not path: raise argparse.ArgumentTypeError("provider must be LABEL=PATH")
    return label,Path(path)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bt",type=Path,required=True)
    p.add_argument("--vanilla",type=Path,required=True)
    p.add_argument("--donor",type=Path)
    p.add_argument("--provider",type=provider,action="append",default=[])
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if a.out.exists(): raise SystemExit("audit output already exists; use fresh output")
    r=scan(a)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"source_file":r["primary_production_file"],"counts":r["focus_occurrence_counts"],
                      "known_providers":{p["label"]:len(p["target_definitions"]) for p in r["active_package_summaries"]},
                      "donor_providers":([x["species"] for x in r["donor_summary"]["target_definitions"]]
                                         if "donor_summary" in r else []),
                      "collisions_if_donor_coenabled":r.get("declared_cross_package_exact_species_collisions")},ensure_ascii=False))
if __name__=="__main__": main()
