#!/usr/bin/env python3
import argparse,gzip,hashlib,json,struct,xml.etree.ElementTree as ET
from pathlib import Path

def entries(path):
    with gzip.open(path,"rb") as gz:
        while True:
            raw=gz.read(4)
            if not raw: break
            if len(raw)!=4: raise ValueError("truncated filename length")
            n=struct.unpack("<i",raw)[0]
            if n<0 or n>255: raise ValueError(f"invalid filename length {n}")
            name_raw=gz.read(n*2)
            if len(name_raw)!=n*2: raise ValueError("truncated filename")
            name=name_raw.decode("utf-16le").replace("\\","/")
            size_raw=gz.read(4)
            if len(size_raw)!=4: raise ValueError("truncated content length")
            size=struct.unpack("<i",size_raw)[0]
            if size<0: raise ValueError("negative content length")
            data=gz.read(size)
            if len(data)!=size: raise ValueError("truncated content")
            yield name,data

def attr_int(e,k,default=-1):
    try:return int(e.attrib.get(k,default))
    except:return default

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("save")
    ap.add_argument("--out")
    ap.add_argument("--needle",action="append",default=[])
    args=ap.parse_args()
    path=Path(args.save)
    files=list(entries(path))
    game=next((b for n,b in files if n.lower()=="gamesession.xml"),None)
    if game is None: raise SystemExit("gamesession.xml missing")
    root=ET.fromstring(game)
    mode=root.find("MultiPlayerCampaign")
    if mode is None: mode=root.find("multiplayercampaign")
    mp=mode.find("map") if mode is not None else None
    bank=mode.find("bank") if mode is not None else None
    current=attr_int(mp,"currentlocation") if mp is not None else -1
    selected=attr_int(mp,"selectedlocation") if mp is not None else -1
    locs={}
    if mp is not None:
        for e in mp.findall("location"):
            i=attr_int(e,"i")
            if i>=0:
                locs[str(i)]={"name":e.attrib.get("name",""),"type":e.attrib.get("type",""),"visited":e.attrib.get("visited","")}
    subfiles=[]
    for n,b in files:
        if n.lower().endswith(".sub"):
            subfiles.append({"name":n,"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)})
    metadata=[]
    if mode is not None:
        for e in mode.iter():
            tag=e.tag.lower()
            if "metadata" in tag:
                metadata.append({"tag":e.tag,"attrib":dict(e.attrib),"text":(e.text or "").strip()[:500]})
    rec={
      "save":str(path),"save_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"save_bytes":path.stat().st_size,
      "root_attrib":dict(root.attrib),"submarine":root.attrib.get("submarine",""),
      "selected_content_packages":root.attrib.get("selectedcontentpackagenames",""),
      "map":{"currentlocation":current,"selectedlocation":selected,"seed":mp.attrib.get("seed","") if mp is not None else "",
             "current":locs.get(str(current)),"selected":locs.get(str(selected))},
      "bank":dict(bank.attrib) if bank is not None else None,
      "metadata":metadata,"contained_files":[n for n,_ in files],"subfiles":subfiles,
      "needle_counts":{needle:{
          "all_files":sum(data.lower().count(needle.encode("utf-8").lower()) for _,data in files),
          "sub_files":sum(data.lower().count(needle.encode("utf-8").lower()) for name,data in files if name.lower().endswith(".sub"))
        } for needle in args.needle}
    }
    out=json.dumps(rec,ensure_ascii=False,indent=2)
    if args.out: Path(args.out).write_text(out,encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=True,indent=2))

if __name__=="__main__":main()
