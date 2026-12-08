#!/usr/bin/env python3
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys

def load_json(p):
    p=pathlib.Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

def run(cmd,log):
    log=pathlib.Path(log);log.parent.mkdir(parents=True,exist_ok=True)
    with log.open("w",encoding="utf-8",errors="replace") as f:
        cp=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,text=True)
    return cp.returncode

def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True)
    ap.add_argument("--config",required=True)
    ap.add_argument("--out",required=True)
    ap.add_argument("--cycles",type=int,default=2)
    a=ap.parse_args()
    root=pathlib.Path(a.root);out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
    cfg=json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    save_dir=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
    save_dir.mkdir(parents=True,exist_ok=True)
    records=[]
    for ship in cfg["ships"]:
        key=ship["key"];name=ship["submarine"];wid=ship["workshop_id"];assert_token=ship.get("assert_token",wid)
        d=out/key;d.mkdir(parents=True,exist_ok=True)
        for old in save_dir.glob("qyz-fleet-matrix-*.save"):
            old.unlink(missing_ok=True)
        save_name=f"qyz-fleet-matrix-{key.lower()}"

        create_txt=d/"G5_CREATE.txt"
        rc_create=run([
            sys.executable,"scripts/probe_fleet_military_campaign_create.py",
            str(root),str(create_txt),name,save_name,assert_token
        ],d/"G5_CREATE_RUN.log")
        create=load_json(create_txt.with_suffix(".json"))

        saves=sorted(save_dir.glob(save_name+"*.save"),key=lambda p:p.stat().st_mtime,reverse=True)
        save_rec=None;save_inspect=None;rc_inspect=None
        if saves:
            sp=saves[0]
            save_rec={"name":sp.name,"bytes":sp.stat().st_size,"sha256":sha256(sp)}
            (d/"G5_SAVE.json").write_text(json.dumps(save_rec,ensure_ascii=False,indent=2),encoding="utf-8")
            inspect_out=d/"G5_SAVE_INSPECT.json"
            rc_inspect=run([
                sys.executable,"scripts/inspect_barotrauma_save.py",str(sp),"--out",str(inspect_out)
            ],d/"G5_SAVE_INSPECT_RUN.log")
            save_inspect=load_json(inspect_out)

        save_identity_ok=bool(save_inspect and save_inspect.get("submarine")==name)
        create_runtime_ok=bool(create and create.get("server_started") and create.get("campaign_started") and
                               create.get("round_started") and not create.get("hard_errors") and save_identity_ok)

        reload_txt=d/"G5_RELOAD.txt"
        rc_reload=None;reload=None
        if create_runtime_ok and saves:
            rc_reload=run([
                sys.executable,"scripts/probe_fleet_military_campaign_reload.py",
                str(root),str(reload_txt),assert_token
            ],d/"G5_RELOAD_RUN.log")
            reload=load_json(reload_txt.with_suffix(".json"))

        for old in save_dir.glob("qyz-fm-g7*.save"):
            old.unlink(missing_ok=True)
        g7_out=d/"G7_RESULT.json"
        rc_g7=run([
            sys.executable,"scripts/probe_fleet_military_g7_lifecycle.py",
            str(root),str(g7_out),str(a.cycles),name,assert_token,f"qyz-fm-g7-{key.lower()}"
        ],d/"G7_RUN.log")
        g7=load_json(g7_out)

        rec={
            "key":key,"submarine":name,"workshop_id":wid,"assert_token":assert_token,
            "g5_create_rc":rc_create,"g5_create":create,"save":save_rec,
            "g5_save_inspect_rc":rc_inspect,"g5_save_inspect":save_inspect,
            "g5_save_identity_ok":save_identity_ok,"g5_create_runtime_ok":create_runtime_ok,
            "g5_reload_rc":rc_reload,"g5_reload":reload,
            "g7_rc":rc_g7,"g7":g7
        }
        rec["g5_pass"]=bool(create_runtime_ok and save_rec and rc_inspect==0 and
                            rc_reload==0 and reload and reload.get("pass"))
        rec["g7_pass"]=bool(rc_g7==0 and g7 and g7.get("pass"))
        rec["pass"]=rec["g5_pass"] and rec["g7_pass"]
        records.append(rec)
        (d/"RESULT.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")

    result={"schema":cfg.get("schema"),"ships":records,
            "pass":len(records)==len(cfg["ships"]) and all(x["pass"] for x in records)}
    (out/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"pass":result["pass"],"ships":[{"key":x["key"],"g5":x["g5_pass"],"g7":x["g7_pass"]} for x in records]},ensure_ascii=True,indent=2))
    if not result["pass"]:sys.exit(2)

if __name__=="__main__":
    main()
