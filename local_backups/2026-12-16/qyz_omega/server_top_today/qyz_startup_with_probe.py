from winpty import PtyProcess
import pathlib,subprocess,time,re,xml.etree.ElementTree as ET
ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
packages=[
 "DLC/Home & Harbor/filelist.xml",
 "LocalMods/LuaCsForBarotrauma/filelist.xml",
 "LocalMods/QYZ_OMEGA_R64_RUNTIME/filelist.xml",
 "LocalMods/QYZ_R64_VHATCH_LOCAL/filelist.xml",
]
root=ET.Element("config",{"version":"1.15.38.1","language":"Simplified Chinese","verboselogging":"false","savedebugconsolelogs":"true","autoordermodlist":"false"})
cps=ET.SubElement(root,"contentpackages");ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"});rp=ET.SubElement(cps,"regularpackages")
for x in packages:ET.SubElement(rp,"package",{"path":x,"enabled":"true"})
tree=ET.ElementTree(root);ET.indent(tree,space="  ");tree.write(ROOT/"config_player.xml",encoding="utf-8",xml_declaration=True)
subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",r"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {$_.Path -eq 'D:\qyz_r25_server_iso\DedicatedServer.exe'}; if($q){$q|Stop-Process -Force}; Start-Sleep -Milliseconds 350"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
p=PtyProcess.spawn(str(ROOT/"DedicatedServer.exe"),cwd=str(ROOT),dimensions=(220,90))
out=[];started=False;end=time.time()+45
while time.time()<end and p.isalive():
 try:
  s=p.read(8192)
  if s:
   out.append(s)
   if re.search(r"Server started",''.join(out),re.I):
    started=True;break
 except Exception: time.sleep(.1)
try:p.write("exit\r\n");time.sleep(.5)
except:pass
try:
 if p.isalive():p.terminate(force=True)
except:pass
txt=''.join(out);(ROOT/"qyz_startup_with_probe.log").write_text(txt,encoding="utf-8",errors="replace")
print("STARTED",started);print(txt[-12000:])
