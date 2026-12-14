#!/usr/bin/env python3
import copy, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET

BASE=pathlib.Path(__file__).resolve().parents[1]
R38=BASE/"runtime"/"QYZ_OMEGA_R38_RUNTIME"/"QYZ-OMEGA_RUNTIME_R38.sub"
R39=BASE/"runtime"/"QYZ_OMEGA_R39_RUNTIME"/"QYZ-OMEGA_RUNTIME_R39.sub"
EVID=BASE/"evidence"/"cloud"/"latest"/"R39_RELEASE_STATIC_RESULT.json"
EXPECTED="e17d221b2274c4bc673016e35bc48e6182286f7e898933db33c537b95e8c361d"
LOCKERS=["1521","1522","1523","1524","1525","1526","1527","1528",
         "1529","1530","1531","1532","1533","1534","1477","1479"]
NOTE="R39: stock 16 existing main-sub diving-suit lockers with vanilla/DLC combat diving suits and oxygen tanks for emergency AI survivability."

def load(p): return ET.fromstring(gzip.decompress(p.read_bytes()))
a,b=load(R38),load(R39)
a_items={e.get("ID"):e for e in a if e.tag=="Item" and e.get("ID")}
b_items={e.get("ID"):e for e in b if e.tag=="Item" and e.get("ID")}

def norm(e):
    return (e.tag, tuple(sorted(e.attrib.items())), tuple(norm(c) for c in e))

checks={}
checks["sha256"]=hashlib.sha256(R39.read_bytes()).hexdigest()==EXPECTED
checks["name"]=b.get("name")=="乾元·极 [R39 RUNTIME]"
ids=[e.get("ID") for e in b if e.get("ID")]
checks["unique_direct_entity_ids"]=len(ids)==len(set(ids))
new_ids=set(b_items)-set(a_items)
checks["exactly_32_new_items"]=len(new_ids)==32 and all(x.isdigit() and int(x)>2424 for x in new_ids)
checks["base_ids_preserved"]=set(a_items).issubset(b_items)

# Prove all pre-existing direct Item entities are byte-semantically identical except
# the intended locker "contained" link.
unchanged=True
changed_existing=[]
for iid,old in a_items.items():
    x=copy.deepcopy(old); y=copy.deepcopy(b_items[iid])
    if iid in LOCKERS:
        xc=x.find("ItemContainer"); yc=y.find("ItemContainer")
        if xc is None or yc is None:
            unchanged=False; changed_existing.append(iid); continue
        yc.set("contained",xc.get("contained",""))
    if norm(x)!=norm(y):
        unchanged=False; changed_existing.append(iid)
checks["all_existing_items_unchanged_except_16_containment_links"]=unchanged

chains=[]
suit_ids=[]; oxy_ids=[]
for lid in LOCKERS:
    locker=b_items.get(lid)
    c=locker.find("ItemContainer") if locker is not None else None
    sid=c.get("contained") if c is not None else None
    suit=b_items.get(sid)
    sc=suit.find("ItemContainer") if suit is not None else None
    oid=sc.get("contained") if sc is not None else None
    oxy=b_items.get(oid)
    ok=(locker is not None and locker.get("identifier")=="descendantdivingsuitlocker"
        and suit is not None and suit.get("identifier")=="combatdivingsuit"
        and oxy is not None and oxy.get("identifier")=="oxygentank"
        and suit.get("conditionpercentage")=="100" and oxy.get("conditionpercentage")=="100")
    chains.append({"locker":lid,"suit":sid,"oxygen":oid,"ok":ok})
    if sid:suit_ids.append(sid)
    if oid:oxy_ids.append(oid)
checks["16_valid_locker_suit_oxygen_chains"]=len(chains)==16 and all(x["ok"] for x in chains)
checks["new_items_exactly_16_suits_16_tanks"]=(
    len(set(suit_ids))==16 and len(set(oxy_ids))==16 and set(suit_ids+oxy_ids)==new_ids)
checks["16_suits_tagged_deepdiving"]=all("deepdiving" in (b_items[x].get("Tags") or "") for x in suit_ids)
checks["no_existing_power_or_path_entities_changed"]=unchanged
checks["r39_note_present"]=NOTE in (b.get("description") or "")

result={"candidate":"R39","sha256":hashlib.sha256(R39.read_bytes()).hexdigest(),
        "filled_lockers":LOCKERS,"chains":chains,"changed_existing_unexpected":changed_existing,
        "checks":checks,"pass":all(checks.values())}
EVID.parent.mkdir(parents=True,exist_ok=True)
EVID.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=True,indent=2))
raise SystemExit(0 if result["pass"] else 2)
