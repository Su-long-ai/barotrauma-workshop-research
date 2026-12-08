#!/usr/bin/env python3
from __future__ import annotations
import json
from pathlib import Path

ROOT=Path("projects/latest_unrestricted_cn_2026-12-07/fleet")
BASE=ROOT/"ACCEPTED_BASELINE_V1.json"
EXT=ROOT/"accepted_extended_v1/STATUS.json"
PROFILES=ROOT/"profiles/FLEET_PROFILE_MANIFEST_V1.json"
OUT=ROOT/"ACTIVE_FLEET_INDEX_V1.json"

def main():
    base=json.loads(BASE.read_text(encoding="utf-8"))
    profiles=json.loads(PROFILES.read_text(encoding="utf-8"))
    active={
        "schema":"fleet-active-index-v1",
        "status":"ACCEPTED",
        "source":"BASELINE_7SHIP",
        "deployable_ship_count":base["deployable_ship_count"],
        "role_counts":base["roles"],
        "profile":base["profile"],
        "runtime_evidence":base["full_v4_result"],
        "profile_sha256":base.get("profile_sha256",""),
        "extension_state":"DTVN_PENDING_OR_NOT_ACCEPTED",
    }
    if EXT.exists():
        ext=json.loads(EXT.read_text(encoding="utf-8"))
        promoted=profiles.get("dtvn_cn_runtime_accepted")
        if (
            ext.get("status")=="FULL_V4_8SHIP_RUNTIME_ACCEPTED"
            and ext.get("deployable_ship_count")==8
            and ext.get("dtvn_child_craft_runtime_pass") is True
            and promoted
            and promoted.get("deployment_status")=="RUNTIME_ACCEPTED"
            and promoted.get("classification")=="FULL_V4_8SHIP_RUNTIME_ACCEPTED"
        ):
            active={
                "schema":"fleet-active-index-v1",
                "status":"ACCEPTED",
                "source":"EXTENDED_8SHIP_DTVN",
                "deployable_ship_count":8,
                "role_counts":ext["role_counts"],
                "profile":promoted["profile"],
                "runtime_evidence":ext["full_v4_result"],
                "dtvn_child_craft_runtime_evidence":ext["dtvn_child_craft_runtime_result"],
                "dtvn_source_workshop_id":ext["dtvn_source_workshop_id"],
                "dtvn_local_package":ext["dtvn_local_package"],
                "dtvn_build_script":ext["dtvn_build_script"],
                "extension_state":"DTVN_ACCEPTED",
            }
    OUT.write_text(json.dumps(active,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(active,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
