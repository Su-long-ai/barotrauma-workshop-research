import json, pathlib
paths = [
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\power_probe_c0024_sustained\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\power_probe_c0025_split\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\power_probe_c0025_hold\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\power_probe_c0026_hold\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\runtime_reload_c0025\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\g6_c0025_canonical_windows\RUN_RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\vital_probe_r0009\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\bilge_probe_r0009_v2\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\weapon_probe_r0009_v2\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\weapon_probe_r0009_individual\RESULT.json",
r"D:\cpod\qyz_renderer\iterations\r18-selfloop\revisions\r0009\report.json",
]
terms=('pass','error','started','confirmed','voltage','engine','reactor','weapon','turret','ammo','oxygen','pump','water','bilge','hull','reload','campaign','g6','transition','receipt','summary','result','status','force','power','load','round','save','phase','vital','ready','runtime')
def compact(obj, depth=0):
    if depth>3:return None
    if isinstance(obj, dict):
        out={}
        for k,v in obj.items():
            kl=k.lower()
            if any(t in kl for t in terms):
                out[k]=compact(v,depth+1) if isinstance(v,(dict,list)) else v
        return out
    if isinstance(obj,list):
        if len(obj)>14:
            return [compact(x,depth+1) for x in obj[:7]]+[f"...({len(obj)} items)"]
        return [compact(x,depth+1) for x in obj]
    return obj
for p in paths:
    print("\n###",pathlib.Path(p).parent.name+"/"+pathlib.Path(p).name)
    try:
        o=json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
        print(json.dumps(compact(o),ensure_ascii=False,indent=2)[:24000])
    except Exception as e: print("ERR",repr(e))
