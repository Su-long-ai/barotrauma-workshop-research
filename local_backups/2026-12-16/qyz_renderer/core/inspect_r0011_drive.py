import pathlib
import qyz_editor

p=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0011\ship.sub")
r=qyz_editor._load_root(p)
items={e.attrib.get("ID"):e for e in list(r) if e.tag=="Item"}
ends={}
for it in items.values():
    cp=it.find("ConnectionPanel")
    if cp is None: continue
    for c in list(cp):
        for lk in c.findall("link"):
            ends.setdefault(lk.attrib.get("w"),[]).append((it.attrib.get("ID"),it.attrib.get("identifier"),c.attrib.get("name"),lk.attrib.get("i")))

def conn_rows(it, wanted=None):
    cp=it.find("ConnectionPanel")
    if cp is None: return
    for c in list(cp):
        n=c.attrib.get("name")
        if wanted and n not in wanted: continue
        print(" ",n,[(lk.attrib.get("w"),ends.get(lk.attrib.get("w"),[])) for lk in c.findall("link")])

print("== STEERING ==")
for it in items.values():
    if it.find("Steering") is not None:
        print("\nSTEERING",it.attrib.get("ID"),it.attrib.get("identifier"),it.attrib.get("rect"))
        conn_rows(it)

print("\n== ENGINES ==")
for it in items.values():
    if it.find("Engine") is not None:
        print("\nENGINE",it.attrib.get("ID"),it.attrib.get("identifier"),it.attrib.get("rect"))
        conn_rows(it,{"set_force","power_in"})

print("\n== PUMPS WITH TARGETLEVEL ==")
for it in items.values():
    cp=it.find("ConnectionPanel")
    if cp is None: continue
    names={c.attrib.get("name") for c in list(cp)}
    if "set_targetlevel" in names:
        print("\nPUMP",it.attrib.get("ID"),it.attrib.get("identifier"),it.attrib.get("rect"))
        conn_rows(it,{"set_targetlevel","set_speed","set_state","power_in"})

print("\n== REACTORS ==")
for it in items.values():
    if it.find("Reactor") is not None or it.find("SingularityReactor") is not None:
        print("\nREACTOR",it.attrib.get("ID"),it.attrib.get("identifier"),it.attrib.get("rect"))
        conn_rows(it,{"power_out","set_fissionrate","set_turbineoutput","set_auto_temp","set_active"})

print("\n== STEERING SIGNAL REACHABILITY SUMMARY ==")
steers=[it for it in items.values() if it.find("Steering") is not None]
for st in steers:
    sid=st.attrib.get("ID")
    cp=st.find("ConnectionPanel")
    for cname in ("velocity_x_out","velocity_y_out","signal_out","position_out"):
        c=next((x for x in list(cp) if x.attrib.get("name")==cname),None) if cp is not None else None
        if c is not None:
            print(sid,cname,[(lk.attrib.get("w"),ends.get(lk.attrib.get("w"),[])) for lk in c.findall("link")])
