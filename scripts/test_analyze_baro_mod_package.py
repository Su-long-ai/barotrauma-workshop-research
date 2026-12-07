from pathlib import Path
import json
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as td:
    root = Path(td) / "mod"
    root.mkdir()
    (root / "filelist.xml").write_text(
        '<ContentPackage Name="T" ModVersion="1"><Item identifier="gun" override="true" /></ContentPackage>',
        encoding="utf-8",
    )
    (root / "ai.lua").write_text('Hook.Add("think", "x", function() end)\nHook.Patch("A","B", function() end)', encoding="utf-8")
    out = Path(td) / "out.json"
    subprocess.run([
        "python3", "scripts/analyze_baro_mod_package.py",
        "--root", str(root), "--workshop-id", "1", "--out", str(out)
    ], check=True)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["identifier_count"] == 1
    assert data["override_identifier_count"] == 1
    assert data["lua_hook_count"] >= 1
    assert data["manifests"]
print("PASS package analyzer smoke")
