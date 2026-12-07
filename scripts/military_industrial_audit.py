#!/usr/bin/env python3
import argparse, csv, json, re
from collections import Counter, defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

def strip_ns(tag):
    return tag.rsplit("}",1)[-1] if "}" in tag else tag

def split_tokens(v):
    if not v: return []
    return [x.strip() for x in re.split(r"[,;]", v) if x.strip()]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--name", default="Deep Diving Armory")
    ap.add_argument("--workshop-id", default="3159849099")
    ap.add_argument("--source-label", default="Steam Workshop / local package")
    a=ap.parse_args()
    src=Path(a.source).resolve()
    out=Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    def resolve_registered(rel):
        p=src/rel
        if p.exists():
            return p, None
        cur=src
        fixed=[]
        for part in Path(rel).parts:
            if not cur.is_dir():
                return p, None
            matches=[x for x in cur.iterdir() if x.name.lower()==part.lower()]
            if len(matches)!=1:
                return p, None
            cur=matches[0]
            fixed.append(cur.name)
        fixed_rel=str(Path(*fixed)).replace("\\\\","/")
        return cur, {"registered":rel,"actual":fixed_rel} if fixed_rel != rel.replace("\\\\","/") else None

    manifest=src/"filelist.xml"
    tree=ET.parse(manifest)
    root=tree.getroot()
    pkg=dict(root.attrib)
    refs=[]
    deps=[]
    for e in root:
        tag=strip_ns(e.tag)
        if "file" in e.attrib:
            p=e.attrib["file"].replace("%ModDir%/","").replace("%ModDir%\\","")
            refs.append({"tag":tag,"path":p})
        if tag.lower()=="dependency":
            deps.append(dict(e.attrib))

    rows=[]
    recipe_edges=[]
    store_rows=[]
    override_rows=[]
    override_blocks=0
    parse_errors=[]
    registered_missing=[]
    registered_case_mismatches=[]
    localization_rows=[]
    localization_tags_by_language=defaultdict(set)
    xml_registered=0
    csharp_files=list(src.rglob("*.cs"))
    lua_files=list(src.rglob("*.lua"))
    dll_files=list(src.rglob("*.dll"))

    for ref in refs:
        p, case_mismatch=resolve_registered(ref["path"])
        if case_mismatch:
            registered_case_mismatches.append({"tag":ref["tag"], **case_mismatch})
        if not p.exists():
            registered_missing.append(ref)
            continue
        if p.suffix.lower()!=".xml":
            continue
        xml_registered+=1
        try:
            xr=ET.parse(p).getroot()
        except Exception as e:
            parse_errors.append({"path":ref["path"],"error":repr(e)})
            continue

        if ref["tag"].lower()=="text":
            direct_tags=[strip_ns(x.tag) for x in list(xr)]
            language=xr.attrib.get("language", xr.attrib.get("Language","")) or "(unspecified)"
            localization_tags_by_language[language].update(direct_tags)
            localization_rows.append({
                "path":ref["path"],
                "language":language,
                "translatedname":xr.attrib.get("translatedname", xr.attrib.get("TranslatedName","")),
                "entry_count":len(direct_tags),
                "unique_entry_tags":len(set(direct_tags)),
            })

        direct=list(xr)
        for node in direct:
            tag=strip_ns(node.tag)
            if tag.lower()=="item":
                ident=node.attrib.get("identifier","")
                if not ident: continue
                price=node.find("Price")
                fab_nodes=node.findall("Fabricate")
                decon_nodes=node.findall("Deconstruct")
                categories=split_tokens(node.attrib.get("category",""))
                tags=split_tokens(node.attrib.get("tags",node.attrib.get("Tags","")))
                row={
                    "identifier":ident,
                    "path":ref["path"],
                    "category":";".join(categories),
                    "tags":";".join(tags),
                    "subcategory":node.attrib.get("subcategory",""),
                    "baseprice": price.attrib.get("baseprice","") if price is not None else "",
                    "sold": node.attrib.get("sold",""),
                    "fabricate_count":len(fab_nodes),
                    "deconstruct_count":len(decon_nodes),
                    "wearable_count":len(node.findall(".//Wearable")),
                    "projectile_count":len(node.findall(".//Projectile")),
                    "melee_count":len(node.findall(".//MeleeWeapon")),
                    "itemcontainer_count":len(node.findall(".//ItemContainer")),
                    "repairable_count":len(node.findall(".//Repairable")),
                    "upgrade_count":len(node.findall(".//Upgrade")),
                    "condition_count":len(node.findall(".//*[@condition]")),
                }
                rows.append(row)
                if price is not None:
                    children=price.findall("Price")
                    if not children:
                        store_rows.append({"identifier":ident,"path":ref["path"],"storeidentifier":"","baseprice":price.attrib.get("baseprice",""),"multiplier":"","minavailable":"","maxavailable":""})
                    for sp in children:
                        store_rows.append({
                            "identifier":ident,"path":ref["path"],
                            "storeidentifier":sp.attrib.get("storeidentifier",""),
                            "baseprice":price.attrib.get("baseprice",""),
                            "multiplier":sp.attrib.get("multiplier",""),
                            "minavailable":sp.attrib.get("minavailable",""),
                            "maxavailable":sp.attrib.get("maxavailable",""),
                        })
                for kind,nodes in (("fabricate",fab_nodes),("deconstruct",decon_nodes)):
                    for rn in nodes:
                        for ing in list(rn):
                            if strip_ns(ing.tag).lower() in ("item","requireditem") and ing.attrib.get("identifier"):
                                recipe_edges.append({
                                    "owner":ident,"kind":kind,
                                    "item":ing.attrib.get("identifier",""),
                                    "amount":ing.attrib.get("amount","1"),
                                    "requiredmoney":rn.attrib.get("requiredmoney",""),
                                    "requiredtime":rn.attrib.get("requiredtime",rn.attrib.get("time","")),
                                    "fabricator":rn.attrib.get("suitablefabricators",""),
                                    "path":ref["path"],
                                })
            elif tag.lower()=="override":
                override_blocks += 1
                children=list(node)
                if not children:
                    override_rows.append({
                        "path":ref["path"],
                        "target_identifier":"",
                        "inner_tag":"",
                        "attributes":json.dumps(dict(node.attrib),ensure_ascii=False,sort_keys=True)
                    })
                for inner in children:
                    override_rows.append({
                        "path":ref["path"],
                        "target_identifier":inner.attrib.get("identifier",""),
                        "inner_tag":strip_ns(inner.tag),
                        "attributes":json.dumps(dict(inner.attrib),ensure_ascii=False,sort_keys=True)
                    })

    id_counts=Counter(r["identifier"] for r in rows)
    duplicate_ids={k:v for k,v in id_counts.items() if v>1}
    cats=Counter()
    tags=Counter()
    for r in rows:
        cats.update([x for x in r["category"].split(";") if x])
        tags.update([x for x in r["tags"].split(";") if x])

    ammo_like=[r for r in rows if any(x in (r["identifier"]+";"+r["tags"]+";"+r["subcategory"]).lower() for x in ("ammo","mag","shell","round","bullet","grenade","rocket"))]
    armor_like=[r for r in rows if any(x in (r["identifier"]+";"+r["tags"]+";"+r["subcategory"]).lower() for x in ("armor","armour","plate","helmet","vest","suit","shield"))]
    weapon_like=[r for r in rows if "Weapon" in r["category"].split(";") or r["projectile_count"]>0 or r["melee_count"]>0]

    localization_coverage={}
    item_ids=set(id_counts)
    for language,loc_tags in localization_tags_by_language.items():
        named={i for i in item_ids if ("entityname."+i) in loc_tags}
        described={i for i in item_ids if ("entitydescription."+i) in loc_tags}
        both=named & described
        neither=item_ids-(named|described)
        localization_coverage[language]={
            "unique_entry_tags":len(loc_tags),
            "item_name_count":len(named),
            "item_description_count":len(described),
            "item_both_count":len(both),
            "item_neither_count":len(neither),
            "item_neither_sample":sorted(neither,key=str.lower)[:100],
        }

    summary={
        "source":a.source_label,
        "workshop_id":a.workshop_id,
        "package":pkg,
        "registered_files":len(refs),
        "registered_xml_files":xml_registered,
        "registered_missing":registered_missing,
        "registered_case_mismatches":registered_case_mismatches,
        "xml_parse_errors":parse_errors,
        "dependencies":deps,
        "top_level_item_prefabs":len(rows),
        "unique_item_identifiers":len(id_counts),
        "duplicate_identifiers":duplicate_ids,
        "override_blocks":override_blocks,
        "override_target_rows":len(override_rows),
        "fabricate_recipe_edges":sum(1 for x in recipe_edges if x["kind"]=="fabricate"),
        "deconstruct_recipe_edges":sum(1 for x in recipe_edges if x["kind"]=="deconstruct"),
        "store_price_rows":len(store_rows),
        "distinct_store_identifiers":len({x["storeidentifier"] for x in store_rows if x["storeidentifier"]}),
        "items_with_fabricate":sum(1 for x in rows if x["fabricate_count"]>0),
        "items_with_deconstruct":sum(1 for x in rows if x["deconstruct_count"]>0),
        "items_with_repairable":sum(1 for x in rows if x["repairable_count"]>0),
        "items_with_upgrade":sum(1 for x in rows if x["upgrade_count"]>0),
        "repairable_components":sum(x["repairable_count"] for x in rows),
        "upgrade_components":sum(x["upgrade_count"] for x in rows),
        "weapon_like_prefabs":len(weapon_like),
        "ammo_like_prefabs":len(ammo_like),
        "armor_like_prefabs":len(armor_like),
        "categories":dict(cats.most_common()),
        "top_tags":dict(tags.most_common(100)),
        "localization_files":localization_rows,
        "localization_languages":dict(Counter((x["language"] or "(unspecified)") for x in localization_rows)),
        "localization_coverage":localization_coverage,
        "csharp_files":len(csharp_files),
        "lua_files":len(lua_files),
        "dll_files":len(dll_files),
        "dll_paths":[str(x.relative_to(src)).replace("\\\\","/") for x in dll_files],
    }
    (out/"SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")

    def write_csv(name, data, fields):
        with (out/name).open("w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data)
    fields=["identifier","path","category","tags","subcategory","baseprice","sold","fabricate_count","deconstruct_count","wearable_count","projectile_count","melee_count","itemcontainer_count","repairable_count","upgrade_count","condition_count"]
    write_csv("ITEM_CATALOG.csv",rows,fields)
    write_csv("RECIPE_EDGES.csv",recipe_edges,["owner","kind","item","amount","requiredmoney","requiredtime","fabricator","path"])
    write_csv("STORE_PRICES.csv",store_rows,["identifier","path","storeidentifier","baseprice","multiplier","minavailable","maxavailable"])
    write_csv("OVERRIDES.csv",override_rows,["path","target_identifier","inner_tag","attributes"])
    write_csv("AMMO_LIKE.csv",ammo_like,fields)
    write_csv("ARMOR_LIKE.csv",armor_like,fields)
    write_csv("WEAPON_LIKE.csv",weapon_like,fields)
    write_csv("LOCALIZATION.csv",localization_rows,["path","language","translatedname","entry_count","unique_entry_tags"])

    md=[]
    md.append(f"# {a.name} source audit")
    md.append("")
    md.append(f"- Source: {a.source_label}")
    md.append(f"- Workshop: {a.workshop_id}")
    md.append(f"- Package modversion: {pkg.get('modversion','?')}")
    md.append(f"- Package gameversion: {pkg.get('gameversion','?')}")
    md.append(f"- Registered files: {len(refs)}; XML: {xml_registered}; missing: {len(registered_missing)}; case mismatches: {len(registered_case_mismatches)}; parse errors: {len(parse_errors)}")
    md.append(f"- Top-level item prefabs: {len(rows)}; unique identifiers: {len(id_counts)}; duplicates: {len(duplicate_ids)}")
    md.append(f"- Weapon-like: {len(weapon_like)}; ammo-like: {len(ammo_like)}; armor/suit-like: {len(armor_like)}")
    md.append(f"- Fabricate recipe edges: {summary['fabricate_recipe_edges']}; deconstruct edges: {summary['deconstruct_recipe_edges']}; store rows: {len(store_rows)} across {summary['distinct_store_identifiers']} named stores")
    md.append(f"- Items with fabrication: {summary['items_with_fabricate']}; deconstruction: {summary['items_with_deconstruct']}; repairable: {summary['items_with_repairable']}; upgrades: {summary['items_with_upgrade']}")
    md.append(f"- Override blocks: {override_blocks}; direct override target rows: {len(override_rows)}")
    md.append(f"- C# source files: {len(csharp_files)}; Lua files: {len(lua_files)}; DLL files: {len(dll_files)}")
    md.append(f"- Localization files: {len(localization_rows)}; languages: {dict(Counter((x['language'] or '(unspecified)') for x in localization_rows))}")
    for lang,cov in localization_coverage.items():
        md.append(f"- {lang} direct current-item coverage: names {cov['item_name_count']}/{len(item_ids)}, descriptions {cov['item_description_count']}/{len(item_ids)}, both {cov['item_both_count']}/{len(item_ids)}")
    md.append("")
    md.append("## Category counts")
    for k,v in cats.most_common(): md.append(f"- {k}: {v}")
    md.append("")
    md.append("## Interpretation")
    md.append("- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.")
    md.append("- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.")
    (out/"README.md").write_text("\n".join(md)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
