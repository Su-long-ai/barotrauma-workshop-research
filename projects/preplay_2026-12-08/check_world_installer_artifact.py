"""Read the world candidate packaging artifact without enabling or applying the bundle."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main(path, expected_xml):
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        manifest=json.loads(archive.read("BUNDLE.json"))
        assert "Install-QYZ.cmd" not in archive.namelist()
        assert manifest["classification"]=="DIAGNOSTIC_NOT_FOR_INSTALL"
        xml=archive.read("profile/"+manifest["profile_name"])
        assert sha(xml)==expected_xml==manifest["profile_sha256"]
        tested_source=os.environ["GITHUB_SHA"]
        tested_harness=os.environ["INSTALLER_HARNESS_COMMIT"]
        actual_harness=subprocess.check_output(["git","rev-parse","HEAD"],encoding="utf-8").strip()
        assert actual_harness==tested_harness and manifest["source_commit"]==tested_source
        fixtures=path.with_name("fixtures.log")
        evidence=fixtures.read_text(encoding="utf-8-sig")
        assert "Ran 16 tests" in evidence and re.search(r"^OK\s*$",evidence,re.M)
        local={}
        for b in manifest["local_packages"]:
            for rel, checksum in b["files"].items():
                assert sha(archive.read("local_packages/"+b["directory"]+"/"+rel))==checksum
            local[b["directory"]]=b["tree_sha256"]
        report={"status":"PASS","schema":1,"scope":"Windows isolated fixture install/read-only checks/rollback plus actual source ZIP. No current-player write or activation.",
                "checked_out_sha":tested_source,"harness_commit":actual_harness,"profile_sha256":expected_xml,
                "fixture_tests_expected":16,"fixtures_stdout_sha256":sha(fixtures.read_bytes()),
                "bundle_sha256":sha(path.read_bytes()),"classification":manifest["classification"],
                "local_tree_sha256":local}
        path.with_name("installer-exact-summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n","utf-8")
        print(json.dumps(report,ensure_ascii=True))

if __name__=="__main__":
    main(Path(sys.argv[1]),sys.argv[2])
