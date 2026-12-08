#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

BOOLS = [
    "EnableColdStorageSkip","EnableGroundItemThrottle","EnableMotionSensorRewrite",
    "EnableWaterDetectorRewrite","EnableRelayRewrite","EnablePowerTransferRewrite",
    "EnablePowerContainerRewrite","EnableWireSkip","EnableHasStatusTagCache",
    "EnableHullSpatialIndex","EnableAnimLOD","EnableCharacterStagger",
    "EnableLadderFix","EnablePlatformFix","EnableZoneSkip","EnableProxySystem",
    "EnableInteractionLabelOpt","EnableButtonTerminalOpt","EnablePumpOpt",
    "EnableMiscParallel","EnableNativeRuntime","EnableSpikeDetector",
    "EnableServerHashSetDedup","AllowClientSync",
]
PROFILES = {
    "server_dedup": {"EnableServerHashSetDedup"},
    "ground_only": {"EnableGroundItemThrottle"},
    "cold_only": {"EnableColdStorageSkip"},
}

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("package_root",type=Path)
    ap.add_argument("--profile",choices=sorted(PROFILES),required=True)
    ap.add_argument("--receipt",type=Path,required=True)
    args=ap.parse_args()
    p=args.package_root/"CSharp"/"Shared"/"Core"/"OptimizerConfig.cs"
    if not p.is_file():raise SystemExit(f"missing {p}")
    text=p.read_text(encoding="utf-8-sig"); original=text
    enabled=PROFILES[args.profile]; changes={}
    for name in BOOLS:
        rx=re.compile(rf"(public\s+static\s+bool\s+{re.escape(name)}\s*=\s*)(true|false)(\s*;)")
        ms=list(rx.finditer(text))
        if len(ms)!=1:raise SystemExit(f"{name}: initializer drift {len(ms)}")
        old=ms[0].group(2);new="true" if name in enabled else "false"
        text=rx.sub(rf"\g<1>{new}\g<3>",text,count=1)
        changes[name]={"from":old,"to":new}
    rx=re.compile(r"(public\s+static\s+int\s+SignalGraphMode\s*=\s*)\d+(\s*;)")
    if len(list(rx.finditer(text)))!=1:raise SystemExit("SignalGraphMode initializer drift")
    text=rx.sub(r"\g<1>0\g<2>",text,count=1)
    p.write_text(text,encoding="utf-8")
    rec={
        "schema":"qyz.performance.itemoptimizer-target-profile.v1",
        "profile":args.profile,
        "scope":"CI_ONLY_NOT_REDISTRIBUTED",
        "enabled_bool_defaults":sorted(enabled),
        "signal_graph_mode":0,
        "source_sha256":hashlib.sha256(original.encode()).hexdigest(),
        "patched_sha256":hashlib.sha256(text.encode()).hexdigest(),
        "changes":changes,
        "historical_freeze_attribution":"UNATTRIBUTED"
    }
    args.receipt.parent.mkdir(parents=True,exist_ok=True)
    args.receipt.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
