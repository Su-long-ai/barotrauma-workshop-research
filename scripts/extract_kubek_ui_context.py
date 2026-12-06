import pathlib,sys,json,datetime
APPID="602960";WID="3822006749"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
md=steamlib/"steamapps"/"workshop"/"content"/APPID/WID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"/"KUBEK_UI_CODE_CONTEXT_V1.txt"
ranges={
"Lua/SBAI/Client/configGui.lua":[(1,180),(1020,1150),(1600,1760),(2080,2350),(2350,3300)],
"Lua/SBAI/Client/guide.lua":[(1,180)],
"Lua/SBAI/Client/crewMiningNotice.lua":[(1,190)],
"Lua/SBAI/Shared/config.lua":[(300,390)],
"Lua/SBAI/Shared/presets.lua":[(1,160)],
"Lua/SBAI/Shared/loadoutMode.lua":[(1,80)],
"Lua/SBAI/Shared/morale.lua":[(1,90)],
"Lua/SBAI/Shared/csharpCheck.lua":[(1,130)],
"Lua/SBAI/Shared/hostWarn.lua":[(1,150)],
"Lua/SBAI/Server/Modules/MarketAmmo.lua":[(760,835)],
"Lua/SBAI.lua":[(1,260)],
}
chunks=[]
for rel,rs in ranges.items():
 p=md/pathlib.PurePosixPath(rel)
 if not p.exists():
  chunks.append(f"===== MISSING {rel} =====\n");continue
 lines=p.read_text(encoding="utf-8",errors="ignore").splitlines()
 for a,b in rs:
  chunks.append(f"===== {rel} lines {a}-{b} =====")
  for i in range(max(1,a),min(len(lines),b)+1):
   chunks.append(f"{i:05d}: {lines[i-1]}")
  chunks.append("")
out.write_text("\n".join(chunks),encoding="utf-8")
print(out)


# Append a concise export/return scan for patchability decisions.
for rel in ["Lua/SBAI/Client/configGui.lua","Lua/SBAI/Shared/presets.lua","Lua/SBAI/Shared/loadoutMode.lua","Lua/SBAI/Shared/morale.lua","Lua/SBAI/Shared/config.lua","Lua/SBAI.lua"]:
 p=md/pathlib.PurePosixPath(rel)
 if not p.exists(): continue
 lines=p.read_text(encoding="utf-8",errors="ignore").splitlines()
 chunks=["","===== EXPORT SCAN "+rel+" ====="]
 for i,line in enumerate(lines,1):
  s=line.strip()
  if s.startswith("return ") or "ConfigGui." in line or "Presets." in line or "LoadoutMode." in line or "Morale." in line:
   chunks.append(f"{i:05d}: {line}")
 with out.open("a",encoding="utf-8") as fh:
  fh.write("\n".join(chunks)+"\n")
