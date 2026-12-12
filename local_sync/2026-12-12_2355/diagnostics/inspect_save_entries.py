
import sys,pathlib,json
sys.path.insert(0,r"D:\baro_mod_sources\r20_strong_batch3_scan")
from inspect_barotrauma_save import entries
p=pathlib.Path(r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\Multiplayer\qyz-r20-strong-contender-junction.save")
rows=[]
for n,b in entries(p):
 rows.append({"name":n,"bytes":len(b),"endoutpost_hits":b.lower().count(b"endoutpost"),"malachite_hits":b.lower().count(b"malachite"),"bastion_hits":b.lower().count(b"bastion")})
print(json.dumps(rows,ensure_ascii=False,indent=2))
