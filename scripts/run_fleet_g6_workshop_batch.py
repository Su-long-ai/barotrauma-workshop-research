#!/usr/bin/env python3
import argparse,json,os,pathlib,subprocess,sys

def load_json(p):
    p=pathlib.Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

def run(cmd,log):
    log=pathlib.Path(log);log.parent.mkdir(parents=True,exist_ok=True)
    with log.open("w",encoding="utf-8",errors="replace") as f:
        cp=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,text=True)
    return cp.returncode

def needle(rec,name):
    return int((((rec or {}).get("needle_counts",{}).get(name,{}) or {}).get("all_files",0)) or 0)

def latest_save(save_dir,prefix):
    xs=sorted(save_dir.glob(prefix+"*.save"),key=lambda p:p.stat().st_mtime,reverse=True)
    return xs[0] if xs else None

def inspect_save(save,out,needles):
    cmd=[sys.executable,"scripts/inspect_barotrauma_save.py",str(save),"--out",str(out)]
    for n in needles: cmd += ["--needle",n]
    rc=run(cmd,out.with_suffix(".run.log"))
    return rc,load_json(out)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True)
    ap.add_argument("--config",required=True)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    root=pathlib.Path(a.root);cfg=json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
    save_dir=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
    save_dir.mkdir(parents=True,exist_ok=True)
    needles=cfg.get("sentinels",[])
    rows=[]
    for ship in cfg["ships"]:
        key=ship["key"];name=ship["submarine"];token=ship.get("path_token","")
        d=out/key;d.mkdir(parents=True,exist_ok=True)
        for old in save_dir.glob("qyz-fm-g6-batch-*.save"): old.unlink(missing_ok=True)
        save_name="qyz-fm-g6-batch-"+key.lower()

        ab_out=d/"AB.json"
        rc_ab=run([sys.executable,"scripts/probe_fleet_military_g6_server.py",str(root),str(ab_out),"create_ab",save_name,name,token],d/"AB_RUN.log")
        ab=load_json(ab_out)
        b_save=latest_save(save_dir,save_name)
        rc_b=b_rec=None
        if rc_ab==0 and b_save:
            rc_b,b_rec=inspect_save(b_save,d/"SAVE_B.json",needles)

        bc_out=d/"BC.json";rc_bc=None;bc=None
        if rc_ab==0 and b_rec:
            rc_bc=run([sys.executable,"scripts/probe_fleet_military_g6_server.py",str(root),str(bc_out),"reload_bc",save_name,name,token],d/"BC_RUN.log")
            bc=load_json(bc_out)
        c_save=latest_save(save_dir,save_name)
        rc_csave=c_rec=None
        if rc_bc==0 and c_save:
            rc_csave,c_rec=inspect_save(c_save,d/"SAVE_C.json",needles)

        cr_out=d/"C_RELOAD.json";rc_cr=None;cr=None
        if rc_bc==0 and c_rec:
            rc_cr=run([sys.executable,"scripts/probe_fleet_military_g6_server.py",str(root),str(cr_out),"reload_c",save_name,name,token],d/"C_RELOAD_RUN.log")
            cr=load_json(cr_out)

        A=(ab or {}).get("origin");B=(ab or {}).get("final")
        B2=(bc or {}).get("origin");C=(bc or {}).get("final");C2=(cr or {}).get("final")
        loc_ok=bool(all([A,B,B2,C,C2]) and A!=B and B==B2 and B!=C and C==C2)
        sent={}
        for n in needles:
            sent[n+"_B"]=needle(b_rec,n);sent[n+"_C"]=needle(c_rec,n)
        sentinel_ok=all(v>0 for v in sent.values()) if sent else True
        phases_ok=all(x and x.get("pass") for x in [ab,bc,cr])
        identity_ok=all(x and x.get("submarine_identity_matched") for x in [ab,bc,cr])
        rec={
          "key":key,"submarine":name,"path_token":token,
          "return_codes":{"ab":rc_ab,"save_b":rc_b,"bc":rc_bc,"save_c":rc_csave,"reload_c":rc_cr},
          "locations":{"A":A,"B":B,"reload_B":B2,"C":C,"reload_C":C2},
          "sentinels":sent,"phase_pass":phases_ok,"identity_pass":identity_ok,
          "location_pass":loc_ok,"sentinel_pass":sentinel_ok,
          "pass":bool(phases_ok and identity_ok and loc_ok and sentinel_ok)
        }
        (d/"RESULT.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
        rows.append(rec)

    result={
      "schema":cfg.get("schema"),"ship_count":len(rows),"ships":rows,
      "gate_scope":"SERVER G6 batch using the same official HeadlessNetworkClient witness as the proven D15 V4 harness",
      "pass":len(rows)==len(cfg["ships"]) and all(r["pass"] for r in rows)
    }
    (out/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"pass":result["pass"],"ships":[{"key":r["key"],"pass":r["pass"],"locations":r["locations"]} for r in rows]},ensure_ascii=True,indent=2))
    if not result["pass"]: sys.exit(2)

if __name__=="__main__": main()
