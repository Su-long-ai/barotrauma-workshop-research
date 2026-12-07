import hashlib,json,pathlib,re,sys,xml.etree.ElementTree as ET,datetime
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")/"steamapps"/"workshop"/"content"/"602960"
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"world_exploration_2026-12-08"/"bridge_compare";out.mkdir(parents=True,exist_ok=True)
pairs=[
 ("EA_DE","3588062852","3666189743"),
 ("SFB_DE","2907491279","3623856461"),
 ("BAROVERHAUL_DE","3448276676","3449453992"),
 ("DE_MISSION_OFFERS","3327602118","3802617374"),
]
def sha(b):return hashlib.sha256(b).hexdigest()
def norm_xml(p):
    try:
        r=ET.parse(p).getroot()
        def rec(e):
            e.attrib=dict(sorted(e.attrib.items()))
            if e.text:e.text=e.text.strip() or None
            if e.tail:e.tail=e.tail.strip() or None
            for c in list(e):rec(c)
        rec(r)
        return ET.tostring(r,encoding="utf-8")
    except Exception:return None
def info(wid):
    d=root/wid
    x={"id":wid,"exists":d.exists(),"title":"","modversion":"","gameversion":"","files":[]}
    if not d.exists():return x
    fl=d/"filelist.xml"
    if fl.exists():
      try:
        rr=ET.parse(fl).getroot();x["title"]=rr.attrib.get("name","");x["modversion"]=rr.attrib.get("modversion","");x["gameversion"]=rr.attrib.get("gameversion","")
      except Exception:pass
    for p in sorted(q for q in d.rglob("*") if q.is_file()):
      rel=str(p.relative_to(d)).replace(chr(92),"/")
      raw=p.read_bytes()
      nx=norm_xml(p) if p.suffix.lower()==".xml" else None
      x["files"].append({"path":rel,"size":len(raw),"raw_sha":sha(raw),"semantic_sha":sha(nx) if nx is not None else None})
    return x
all_ids=sorted({x for _,a,b in pairs for x in (a,b)})
mods={i:info(i) for i in all_ids}
res=[]
for name,a,b in pairs:
    A,B=mods[a],mods[b]
    am={f["path"]:f for f in A["files"]};bm={f["path"]:f for f in B["files"]}
    common=sorted(set(am)&set(bm));onlya=sorted(set(am)-set(bm));onlyb=sorted(set(bm)-set(am))
    exact=[];semantic=[];changed=[]
    for p in common:
      if am[p]["raw_sha"]==bm[p]["raw_sha"]:exact.append(p)
      elif am[p]["semantic_sha"] and am[p]["semantic_sha"]==bm[p]["semantic_sha"]:semantic.append(p)
      else:changed.append(p)
    res.append({"pair":name,"a":{k:A[k] for k in ("id","title","modversion","gameversion")},"b":{k:B[k] for k in ("id","title","modversion","gameversion")},
      "counts":{"a":len(A["files"]),"b":len(B["files"]),"common_paths":len(common),"exact_same":len(exact),"semantic_same_extra":len(semantic),"changed_common":len(changed),"only_a":len(onlya),"only_b":len(onlyb)},
      "exact_same":exact,"semantic_same_extra":semantic,"changed_common":changed,"only_a":onlya,"only_b":onlyb})
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"pairs":res,"mods":mods}
(out/"BRIDGE_COMPARISON_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
with (out/"BRIDGE_COMPARISON_V1.md").open("w",encoding="utf-8") as f:
  f.write("# World bridge comparison V1\n\n")
  for x in res:
    f.write("## "+x["pair"]+"\n\n")
    f.write(f"- A: {x['a']}\n- B: {x['b']}\n- counts: {x['counts']}\n")
    f.write("- changed common: "+", ".join(x["changed_common"])+"\n")
    f.write("- only A: "+", ".join(x["only_a"])+"\n")
    f.write("- only B: "+", ".join(x["only_b"])+"\n\n")
print(json.dumps([{k:x[k] for k in ("pair","a","b","counts","changed_common","only_a","only_b")} for x in res],ensure_ascii=False,indent=2))
