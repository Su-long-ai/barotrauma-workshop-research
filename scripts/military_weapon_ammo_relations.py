#!/usr/bin/env python3
import argparse, collections, json, pathlib, re, xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument("--package", action="append", required=True, help="LABEL=ROOT")
ap.add_argument("--out", required=True, type=pathlib.Path)
a=ap.parse_args()

def split_tokens(s):
    if not s: return []
    s=s.replace("|",",").replace(";",";")
    return [x.strip() for x in re.split(r"[,;]",s) if x.strip()]

def local(tag):
    return tag.split("}")[-1] if isinstance(tag,str) else str(tag)

packages={}
for spec in a.package:
    label,root_s=spec.split("=",1)
    root=pathlib.Path(root_s)
    items={}
    parse_errors=[]
    for p in root.rglob("*.xml"):
        try:
            tree=ET.parse(p)
        except Exception as e:
            parse_errors.append({"path":p.relative_to(root).as_posix(),"error":str(e)})
            continue
        for node in tree.iter():
            if local(node.tag).lower()!="item": continue
            ident=node.attrib.get("identifier") or node.attrib.get("Identifier")
            if not ident: continue
            # only prefab-like Item nodes with child components; nested inventory Item refs usually have no component children
            children=list(node)
            if not children: continue
            tags=set(split_tokens(node.attrib.get("tags","")))
            accept=[]
            component_tags=[]
            for d in node.iter():
                t=local(d.tag)
                tl=t.lower()
                if tl in {"itemcontainer","rangedweapon","meleeweapon","projectile","holdable","wearable","repairable"}:
                    component_tags.append(t)
                if tl in {"containable","containeditem","itemcontainer"}:
                    attrs=dict(d.attrib)
                    vals=[]
                    for k,v in attrs.items():
                        if k.lower() in {
                            "items","item","identifiers","identifier","itemidentifier",
                            "tags","itemtags","containableitems","containabletags"
                        }:
                            vals.extend(split_tokens(v))
                    if vals:
                        accept.append({"tag":t,"tokens":vals,"attrs":attrs})
            items[ident]={
                "identifier":ident,
                "path":p.relative_to(root).as_posix(),
                "tags":sorted(tags),
                "category":node.attrib.get("category",""),
                "subcategory":node.attrib.get("subcategory",""),
                "baseprice":node.attrib.get("baseprice"),
                "component_tags":sorted(set(component_tags)),
                "accept_rules":accept,
            }

    tag_index=collections.defaultdict(set)
    for ident,row in items.items():
        for tag in row["tags"]:
            tag_index[tag].add(ident)

    relations=[]
    for ident,row in items.items():
        if not row["accept_rules"]: continue
        accepted=set()
        evidence=[]
        for rule in row["accept_rules"]:
            resolved=set()
            for tok in rule["tokens"]:
                if tok in items: resolved.add(tok)
                resolved |= tag_index.get(tok,set())
            if resolved:
                accepted |= resolved
                evidence.append({"rule":rule,"resolved":sorted(resolved)})
        # filter obvious self and keep likely ammo/projectiles based on tags/category/components
        likely=[]
        for aid in sorted(accepted):
            if aid==ident: continue
            ar=items[aid]
            s=(";".join(ar["tags"])+";"+ar["category"]+";"+ar["subcategory"]).lower()
            if any(x in s for x in (
                "ammo","magazine","round","shell","grenade","harpoon","spear","rocket",
                "missile","projectile","batterycell","fuelcell","fuel"
            )) or "Projectile" in ar["component_tags"]:
                likely.append(aid)
        if likely:
            relations.append({
                "weapon":ident,
                "path":row["path"],
                "baseprice":row["baseprice"],
                "tags":row["tags"],
                "component_tags":row["component_tags"],
                "accepted_ammo":likely,
                "evidence":evidence,
            })

    packages[label]={
        "root":str(root),
        "item_count":len(items),
        "parse_errors":parse_errors,
        "relation_count":len(relations),
        "relations":relations,
    }

a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(json.dumps({"packages":packages},ensure_ascii=False,indent=2),encoding="utf-8")
for k,v in packages.items():
    print(k, "items",v["item_count"],"relations",v["relation_count"],"parse_errors",len(v["parse_errors"]))
