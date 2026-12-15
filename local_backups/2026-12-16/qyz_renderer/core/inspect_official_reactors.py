import pathlib, json, sys
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor
root=pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\Content\Submarines")
for p in sorted(root.glob("*.sub")):
    try:r=qyz_editor._load_root(p)
    except Exception:continue
    for e in r:
        if e.tag=="Item" and e.find("Reactor") is not None:
            a=e.find("Reactor").attrib
            print(p.name,e.attrib.get("identifier"),json.dumps(a,ensure_ascii=False))
