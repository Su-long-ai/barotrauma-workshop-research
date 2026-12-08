#!/usr/bin/env python3
"""Artifact-only installer V2 fixture and pinned exact-profile diagnostic."""
import argparse
import io
import json
from pathlib import Path
import os
import platform
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

import build_preplay_delivery as build
import test_preplay_delivery
from install_preplay import digest, json_bytes

EXACT = "2e8617d20b503e00c047d4281e0076a32f1d837d"
PROFILE = "QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml"
PROFILE_SHA = "929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a"
ROOT = "projects/preplay_2026-12-08/"
CANDIDATE = ROOT+"CANDIDATE_WORLD_NO_BT.json"
STEAM = ROOT+"STEAM_REQUIRED_ITEMS_LIVE_2026-12-08.json"


def fixture(repo, out):
    harness=subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
    if not re.fullmatch(r"[a-f0-9]{40}",harness):
        raise ValueError("missing exact tools checkout")
    if os.environ.get("GITHUB_ACTIONS")=="true" and harness!=os.environ["GITHUB_SHA"]:
        raise ValueError("runner source checkout drift")
    if sys.version_info[:2]!=(3,11):
        raise ValueError("exercise the supported Python 3.11 floor")
    suite=unittest.defaultTestLoader.loadTestsFromModule(test_preplay_delivery)
    tests=unittest.TextTestRunner(verbosity=2).run(suite)
    if not tests.wasSuccessful() or tests.skipped or tests.testsRun!=19:
        raise ValueError("expected all 19 cache/installer fixture checks, no skips")
    out.mkdir(parents=True,exist_ok=True)
    zip_path=out/"WORLD_NO_BT_INSTALLER_V2_DIAGNOSTIC.zip"
    index,zip_sha=build.build(build.Repo(repo,EXACT),PROFILE,CANDIDATE,STEAM,zip_path)
    with tempfile.TemporaryDirectory() as tmp:
        replay=Path(tmp)/"replay.zip"
        index2,repeat_sha=build.build(build.Repo(repo,EXACT),PROFILE,CANDIDATE,STEAM,replay)
        if zip_sha!=repeat_sha or index!=index2:
            raise ValueError("installer payload is not reproducible")
    if (index["profile_sha256"]!=PROFILE_SHA or index["classification"]!="DIAGNOSTIC_NOT_FOR_INSTALL"
            or index.get("workshop_cache_policy")):
        raise ValueError("incorrect frozen profile or diagnostic scope")
    with zipfile.ZipFile(zip_path) as z:
        if "Install-QYZ.cmd" in z.namelist() or z.testzip() is not None:
            raise ValueError("invalid installer/CRC in diagnostic")
        scripts={n:digest(z.read(n)) for n in ("install_preplay.py","BUNDLE.json")}
    root=Path(__file__).resolve().parent
    tools={n:digest((root/n).read_bytes().replace(b"\r\n",b"\n"))
           for n in ("install_preplay.py","build_preplay_delivery.py","test_preplay_delivery.py","ci_cache_v2_fixture.py")}
    receipt={"schema":1,"status":"PASS","tested_source_commit":EXACT,"harness_commit":harness,
             "profile_sha256":PROFILE_SHA,"diagnostic_zip_sha256":zip_sha,"tools_sha256_lf":tools,"archive_members_sha256":scripts,
             "passed":tests.testsRun,"failed":0,"skipped":0,"platform":platform.system(),
             "python_version":platform.python_version(),"classification":index["classification"],
             "no_game_executed":True,"cache_exception_not_implicitly_approved":True}
    (out/"installer-v2-exact.json").write_bytes(json_bytes(receipt))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    try:
        fixture(args.repo,args.out)
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:
        print(f"FAIL: {exc}",file=sys.stderr)
        sys.exit(2)

