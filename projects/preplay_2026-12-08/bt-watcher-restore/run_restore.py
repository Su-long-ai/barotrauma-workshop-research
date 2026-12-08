"""Run the existing native harness with a single runner-only archived-identity overlap correction."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bt-event-gate"))
import run as gate

DONOR="2831987252"
BT="2518816103"
RESTORE_PACKAGE="QYZ Test Only - Historical Watcherold Identity"
PLAN_SHA="9b0a57c777666b8b421bae8a03cee315e1e72ef351a96a4f2cb253a6374ab94e"
OVERLAY="bt-watcher-audit-isolated-only"

def get_workshop(libraries, wid):
    for lib in libraries:
        p=lib/"steamapps"/"workshop"/"content"/"602960"/wid
        if (p/"filelist.xml").is_file():
            if not p.resolve().is_relative_to(lib.resolve()) or p.is_symlink():
                raise ValueError("Workshop input escaped")
            return p
    raise ValueError("official source item not downloaded: "+wid)

def add_restore(server, library, steamcmd, proof):
    rt=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    gate.boundary([server,library,steamcmd])
    stock=get_workshop((library,steamcmd),BT)
    donor=get_workshop((library,steamcmd),DONOR)
    stage_root=HERE/"navigation-source"
    with tempfile.TemporaryDirectory(prefix="qyz-watcher-native-",dir=rt) as job:
        scratch=Path(job)
        plan=scratch/"footprint.json"
        # Read the tracked intended bytes independent of Windows CRLF conversion.
        ref=(stage_root/"WATCHEROLD_OFFICIAL_FOOTPRINT.json").relative_to(gate.ROOT).as_posix()
        raw=subprocess.check_output(["git","cat-file","blob","HEAD:"+ref])
        if hashlib.sha256(raw).hexdigest()!=PLAN_SHA:
            raise ValueError("official navigation footprint drift")
        plan.write_bytes(raw)
        staged=scratch/OVERLAY
        receipt=scratch/"stage.json"
        subprocess.run([sys.executable,str(stage_root/"stage_bt_watcherold_audit.py"),"--bt",str(stock),"--donor",str(donor),
                        "--vanilla",str(server),"--source-plan",str(plan),"--out",str(staged),"--receipt",str(receipt)],check=True)
        result=json.loads(receipt.read_bytes())
        if result["restored_exact_id"]!="Watcherold" or result["still_unresolved"]!="Charybdisdol":
            raise ValueError("test stage would use a different species")
        dest=server/"LocalMods"/OVERLAY
        if dest.exists() or dest.parent.is_symlink():
            raise ValueError("existing or unsafe restoration staging target")
        shutil.copytree(staged,dest)
        real_manifest=dest/"filelist.xml"
        if gate.sha(real_manifest)!=result["output_filelist_sha256"]:
            raise ValueError("restoration package filelist SHA changed after move")
        config=server/"config_player.xml"
        # The owned stock and all frozen B0 packages retain their original order.
        xml=ET.parse(config); regular=xml.find("contentpackages/regularpackages")
        reg=[el.get("path") for el in regular]
        proof["stock_plus_B0_materialized_config_sha256"]=proof["materialized_config_sha256"]
        where="LocalMods/"+OVERLAY+"/filelist.xml"
        if len(reg)!=22 or reg.count("LocalMods/"+BT+"/filelist.xml")!=1:
            raise ValueError("locked base order before restorative layer mismatched")
        ET.SubElement(regular,"package",{"path":where,"enabled":"true"})
        xml.write(config,encoding="utf-8",xml_declaration=True)
        game_order=[el.get("path") for el in ET.parse(config).find("contentpackages/regularpackages")]
        if game_order!=reg+[where]:raise ValueError("restoration effective order drift")
        proof["normalized_load_order"].append({"index":len(reg)+1,"entry_type":"IsolatedTestOnly","workshop_id":None,
             "profile_name":RESTORE_PACKAGE,"manifest_name":RESTORE_PACKAGE,"manifest_altnames":"",
             "manifest_workshop_id":"","declared_mod_version":"0.0.1","declared_game_version":"1.15.34.1",
             "filelist_sha256":result["output_filelist_sha256"],"materialized_config_entry":where})
        proof["materialized_config_sha256"]=gate.sha(config)
        proof["watcher_restore_static_receipt"]=result
        proof["actual_active_order_after_local_watcher_recovery"]=game_order
        proof["diagnostic_variant"]="B0_PLUS_ORIGINAL_BT_PLUS_LOCAL_OFFICIAL_DONOR_WATCHEROLD_ONLY"
        proof["redistribution"]="NOT_WORKSHOP; never publish the generated six old assets"

def main():
    original=gate.load_plan
    def load(suite):
        rs,ids,proof=original(suite)
        if suite!="stock":raise ValueError("restoration only against stock original BT")
        proof["diagnostic_variant"]="B0_PLUS_ORIGINAL_BT_PLUS_LOCAL_OFFICIAL_DONOR_WATCHEROLD_ONLY"
        proof["only_download_unloaded_donor"]=DONOR
        return rs,ids+[DONOR],proof
    gate.load_plan=load
    bind=gate.base.materialize
    def bind_restore(server,library,steamcmd,rows,proof):
        bind(server,library,steamcmd,rows,proof)
        try:add_restore(server,library,steamcmd,proof)
        except subprocess.CalledProcessError as exc:
            raise ValueError(f"source restore generator refused; exit {exc.returncode}") from exc
    gate.base.materialize=bind_restore
    return gate.main()

if __name__=="__main__":sys.exit(main())
