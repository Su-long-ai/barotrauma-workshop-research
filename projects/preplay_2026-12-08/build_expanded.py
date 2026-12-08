"""Compose exact, experiment-only A/B profiles from the frozen world and rich candidates."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
PROF = ROOT / "release/steam-ready-v1/profiles"
PACKS = PROF.parent / "workshop_packages"
HERE = Path(__file__).resolve().parent
WORLD = "QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml"
RICH = "QYZ_ONE_CLICK_PREPLAY_V1.xml"
SAFE = "QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml"
BASE_LOCK = {
    WORLD:"929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a",
    RICH:"b1b97d830a0829c4483247b933efe2c99bceab6f7db348ccb7ccaee5bc033f87",
    SAFE:"e8ffdd6947bb9748ce3afdb875252a5d6d4df1081bbb7cb376e2980c85c2c255",
}
A = ("2811300302", "3783463427", "3638836658", "3231293294",
     "QYZ BetterHealthUI CN Delta 2.3.0.2", "3822006749", "QYZ Kubek CN Full 3.5.6", "3603749650")
B = ("2389600483", "3848036735", "3850067179", "3116931023")
E = "3623124595"
LUA = "2559634234"
TSM = "2852411866"
B_VESSELS = ["Bastion F 1.06","[LRSS] D-15歼星舰"]
TEST_VESSELS = {"A":["Azimuth"],"B":B_VESSELS,"B0":B_VESSELS}


def digest(data):
    return sha256(data).hexdigest()


def key(el):
    return el.get("id") or el.get("name") or el.tag


def load(name):
    raw=(PROF/name).read_bytes()
    if name in BASE_LOCK and digest(raw)!=BASE_LOCK[name]:
        raise ValueError("source profile bytes drifted: "+name)
    return ET.fromstring(raw),digest(raw)


def closure(ids):
    receipt=json.loads((HERE/"STEAM_REQUIRED_ITEMS_LIVE_2026-12-08.json").read_bytes())
    rows={r["id"]:r for r in receipt["workshop_public_rows"]}
    published=set((PROF.parent/"collection/WORKSHOP_IDS_V2.txt").read_text("utf-8-sig").split())
    seen=set()
    queue=list(ids)
    edges=[]
    while queue:
        ident=queue.pop(0)
        if ident in seen:
            continue
        row=rows[ident]
        if row["status"]!="OK" or row["visibility"]!="Public" or ident not in published:
            raise ValueError("missing current public Workshop metadata/catalog id "+ident)
        seen.add(ident)
        for child in row["children"]:
            edges.append([ident,child])
            queue.append(child)
    return sorted(seen),sorted(seen-set(ids)),sorted(edges)


def local_support(keys):
    positions={value:i for i,value in enumerate(keys)}
    out={}
    for file in sorted(PACKS.glob("*/filelist.xml")):
        decl=ET.parse(file).getroot()
        name=decl.get("name")
        if name not in positions:
            continue
        depends={}
        for d in decl.findall("Dependency"):
            if d.get("isoptional","").casefold()=="true":
                continue
            ids=re.findall(r"\d+",d.get("ids",""))
            if len(ids)!=1 or ids[0] not in positions or positions[ids[0]]>=positions[name] or d.get("order","").casefold()!="below":
                raise ValueError("local dependency/order not satisfied in profile: "+name)
            depends[ids[0]]=positions[ids[0]]
        text_lists=list((file.parent/"Texts").glob("*.xml"))
        leaves=sum(sum(1 for x in ET.parse(p).getroot().iter() if not len(x)) for p in text_lists)
        if not leaves:
            raise ValueError("the intended Chinese patch has no text keys: "+name)
        if name in out:
            raise ValueError("ambiguous support package: "+name)
        out[name]={"folder":file.parent.name,"required_enabled_order":depends,"chinese_leaf_keys":leaves,
                   "file_hashes":{p.relative_to(file.parent).as_posix():digest(p.read_bytes())
                                  for p in sorted(file.parent.rglob("*")) if p.is_file()}}
    return out


def compose(tier):
    base, world_hash=load(WORLD)
    rich, rich_hash=load(RICH)
    safe,safe_hash=load(SAFE)
    index={key(x):x for x in rich}
    root=ET.Element("mods",{"name":"QYZ PREPLAY expanded "+tier+" 1.15.34.1"})
    for e in base:
        if key(e)==LUA:
            root.append(deepcopy(index[E]))
        root.append(deepcopy(e))
    root.extend(deepcopy(index[k]) for k in A)
    if tier in {"B","B0"}:
        root.extend(deepcopy(index[k]) for k in B if tier=="B" or k!="3848036735")
    keys=[key(e) for e in root]
    ids=[e.get("id") for e in root if e.tag=="Workshop"]
    locals_=[e.get("name") for e in root if e.tag=="Local"]
    expected=({"A":12,"B":16,"B0":15}[tier],6)
    if (len(ids),len(locals_))!=expected or len(keys)!=len(set(keys)):
        raise ValueError("candidate count/order duplication")
    active_set=set(keys)
    if not set(map(key,base))<=active_set or not {"2764968387","2518816103"}.isdisjoint(active_set):
        raise ValueError("lost frozen world mod or selected blocked EA/BT")
    if [x for x in keys if x in set(map(key,base))] != list(map(key,base)):
        raise ValueError("frozen world relative order changed")
    all_subscribe,sub_only,edges=closure(ids)
    supports=local_support(keys)
    if set(supports)!=set(locals_):
        raise ValueError("missing local support metadata")
    ET.indent(root)
    gen=ET.tostring(root,encoding="utf-8",xml_declaration=True)
    filename=f"QYZ_ONE_CLICK_PREPLAY_EXPANDED_{tier}_V1.xml"
    receipt={"schema":1,"disposition":"TEST_CANDIDATE_NOT_RELEASED","game_version":"1.15.34.1",
             "base_git_sha":"2e8617d20b503e00c047d4281e0076a32f1d837d","source":WORLD,"source_digest":world_hash,
             "reference_profile_hashes":{RICH:rich_hash,SAFE:safe_hash}, "historical_source":"c5f7185a",
             "target":filename,"target_digest":digest(gen),"entries":len(keys),"workshop":len(ids),"local":len(locals_),
             "profile_order":keys,"workshop_active":ids,"public_subscription_closure":all_subscribe,
             "subscription_only_not_enabled":sub_only,"public_soft_edges":edges,"local_support":supports,
             "test_vessels":TEST_VESSELS[tier],"do_not_enable_blocked":["2518816103","2764968387","3736991687","3073925793"],
             "delivery_boundary":"No Steam edits. Public ids are not private workshop replacements; local support delivery is separately gated."}
    return filename,gen,receipt


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    a=p.parse_args()
    for tier in ("A","B","B0"):
        xml,gen,receipt=compose(tier)
        outputs={PROF/xml:gen,HERE/f"CANDIDATE_EXPANDED_{tier}.json":(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n").encode()}
        for path, raw in outputs.items():
            if a.check:
                if path.read_bytes()!=raw:
                    raise ValueError("generated file drift: "+str(path))
            else:
                path.write_bytes(raw)
        if tier=="B0":
            _,_,with_rebound=compose("B")
            if [k for k in with_rebound["profile_order"] if k!="3848036735"]!=receipt["profile_order"]:
                raise ValueError("B0 must differ from B only by the optional performance mod")
        print(tier,receipt["entries"],receipt["target_digest"],len(receipt["public_subscription_closure"]),receipt["subscription_only_not_enabled"])


if __name__=="__main__":
    main()
