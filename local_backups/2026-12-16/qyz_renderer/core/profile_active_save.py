import xml.etree.ElementTree as ET, pathlib, collections, json, os
base=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"temp"
paths=[base/"gamesession.xml",base/"Camel.sub"]
out={}
for p in paths:
    rec={"path":str(p),"size":p.stat().st_size}
    try:
        root=ET.parse(p).getroot()
        rec["root"]=root.tag
        tags=collections.Counter(e.tag for e in root.iter())
        rec["top_tags"]=tags.most_common(30)
        ids=collections.Counter()
        items=[]
        for e in root.iter():
            if e.tag.lower()=="item":
                ident=(e.attrib.get("identifier") or e.attrib.get("Identifier") or e.attrib.get("name") or "")
                ids[ident]+=1
                items.append(e)
        rec["item_count"]=len(items)
        rec["top_item_identifiers"]=ids.most_common(60)
        # Containment / inventory heuristics.
        contained=0
        containers=0
        for e in items:
            if any(c.tag.lower() in ("itemcontainer","inventory") for c in list(e)):
                containers+=1
            if any(k.lower() in ("contained","container","inventoryslot","parentinventoryid") for k in e.attrib):
                contained+=1
        rec["containerish_items"]=containers
        rec["contained_attr_items"]=contained
        # Character / submarine counts and names
        rec["characters"]=[{k:v for k,v in e.attrib.items() if k.lower() in ("name","speciesname","identifier","id")} for e in root.iter() if e.tag.lower()=="character"][:100]
        rec["submarines"]=[e.attrib for e in root.iter() if e.tag.lower()=="submarine"][:50]
    except Exception as ex:
        rec["error"]=repr(ex)
    out[p.name]=rec
print(json.dumps(out,ensure_ascii=False,indent=2))
