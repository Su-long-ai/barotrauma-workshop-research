from winpty import PtyProcess
import pathlib,subprocess,time,re,xml.etree.ElementTree as ET,json
ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
variants=[
 ("dlc",["DLC/Home & Harbor/filelist.xml"]),
 ("dlc_luacs",["DLC/Home & Harbor/filelist.xml","LocalMods/LuaCsForBarotrauma/filelist.xml"]),
 ("dlc_luacs_r64",["DLC/Home & Harbor/filelist.xml","LocalMods/LuaCsForBarotrauma/filelist.xml","LocalMods/QYZ_OMEGA_R64_RUNTIME/filelist.xml"]),
]
def write_cfg(packages):
 root=ET.Element("config",{"version":"1.15.38.1","language":"Simplified Chinese","verboselogging":"false","savedebugconsolelogs":"true","autoordermodlist":"false"})
 cps=ET.SubElement(root,"contentpackages")
 ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
 rp=ET.SubElement(cps,"regularpackages")
 for x in packages:ET.SubElement(rp,"package",{"path":x,"enabled":"true"})
 tree=ET.ElementTree(root);ET.indent(tree,space="  ");tree.write(ROOT/"config_player.xml",encoding="utf-8",xml_declaration=True)
def kill():
 subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",r"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {$_.Path -eq 'D:\qyz_r25_server_iso\DedicatedServer.exe'}; if($q){$q|Stop-Process -Force}; Start-Sleep -Milliseconds 350"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
results=[]
for name,pkgs in variants:
 kill();write_cfg(pkgs)
 p=PtyProcess.spawn(str(ROOT/"DedicatedServer.exe"),cwd=str(ROOT),dimensions=(220,90))
 out=[];end=time.time()+40;started=False
 while time.time()<end and p.isalive():
  try:
   s=p.read(8192)
   if s:
    out.append(s)
    txt=''.join(out)
    if re.search(r"Server started",txt,re.I):started=True;break
  except Exception:
   time.sleep(.1)
 try:p.write("exit\r\n");time.sleep(.5)
 except:pass
 try:
  if p.isalive():p.terminate(force=True)
 except:pass
 txt=''.join(out)
 (ROOT/f"qyz_startup_{name}.log").write_text(txt,encoding="utf-8",errors="replace")
 results.append({"name":name,"started":started,"tail":txt[-5000:]})
 print("VARIANT",name,"STARTED",started)
 if not started:
  print(txt[-8000:])
  break
kill()
(ROOT/"qyz_startup_matrix.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps([{k:v for k,v in x.items() if k!="tail"} for x in results],ensure_ascii=False,indent=2))
