import pathlib, json
import qyz_editor
base=pathlib.Path.home()/r"AppData/Local/Daedalic Entertainment GmbH/Barotrauma/temp"
subs=sorted(base.glob("*.sub"), key=lambda p:p.stat().st_mtime, reverse=True)
p=subs[0]
r=qyz_editor._load_root(p)
print("TEMP_SUB",p)
print("ROOT_NAME",r.attrib.get("name"),"GAMEVERSION",r.attrib.get("gameversion"))
items={e.attrib.get("ID"):e for e in list(r) if e.tag=="Item"}
for iid in ("237","1404","1934","1935","1456","1457","1458","1469","1470","1471","1472","1473","1474","1475","1476"):
    e=items.get(iid)
    if e is None:
        print(iid,"MISSING"); continue
    row={"id":iid,"ident":e.attrib.get("identifier"),"rect":e.attrib.get("rect")}
    for tag in ("Steering","RelayComponent","Engine","Pump"):
        c=e.find(tag)
        if c is not None: row[tag]=dict(c.attrib)
    print(json.dumps(row,ensure_ascii=False))
