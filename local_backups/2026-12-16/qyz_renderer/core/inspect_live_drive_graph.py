import pathlib
import qyz_editor
base=pathlib.Path.home()/r"AppData/Local/Daedalic Entertainment GmbH/Barotrauma/temp"
p=sorted(base.glob("*.sub"),key=lambda p:p.stat().st_mtime,reverse=True)[0]
r=qyz_editor._load_root(p)
items={e.attrib.get("ID"):e for e in list(r) if e.tag=="Item"}
ends={}
for it in items.values():
    cp=it.find("ConnectionPanel")
    if cp is None: continue
    for c in list(cp):
        for lk in c.findall("link"):
            ends.setdefault(lk.attrib.get("w"),[]).append((it.attrib.get("ID"),it.attrib.get("identifier"),it.attrib.get("rect"),c.attrib.get("name"),lk.attrib.get("i")))
def show(it,names=None):
    cp=it.find("ConnectionPanel")
    if cp is None:return
    for c in list(cp):
        n=c.attrib.get("name")
        if names and n not in names: continue
        ls=[(lk.attrib.get("w"),ends.get(lk.attrib.get("w"),[])) for lk in c.findall("link")]
        if ls or n in ("velocity_x_out","velocity_y_out","set_force","set_targetlevel","power_in"):
            print(" ",n,ls)
print("TEMP",p)
for title,tag,names in [
    ("STEERING","Steering",None),
    ("ENGINES","Engine",{"set_force","power_in"}),
    ("PUMPS","Pump",{"set_targetlevel","set_speed","set_state","power_in"}),
    ("RELAYS","RelayComponent",{"signal_in1","signal_in2","signal_out1","signal_out2","set_state","toggle_state"})
]:
    print("\n==",title,"==")
    for it in items.values():
        c=it.find(tag)
        if c is None: continue
        if tag=="Pump":
            cp=it.find("ConnectionPanel")
            if cp is None or not any(x.attrib.get("name")=="set_targetlevel" for x in list(cp)): continue
        print("\n",it.attrib.get("ID"),it.attrib.get("identifier"),it.attrib.get("rect"),tag,dict(c.attrib))
        show(it,names)
