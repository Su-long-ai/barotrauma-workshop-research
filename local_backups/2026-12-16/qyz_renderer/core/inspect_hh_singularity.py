import pathlib, json, sys
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor
root=pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\DLC\Home & Harbor")
for p in root.rglob("*.sub"):
    try:r=qyz_editor._load_root(p)
    except Exception:continue
    for e in r:
        if e.tag=="Item" and e.attrib.get("identifier")=="singularityreactor":
            comp=e.find("SingularityReactor")
            if comp is not None:
                print(p.name,e.attrib.get("ID"),json.dumps(comp.attrib,ensure_ascii=False))
