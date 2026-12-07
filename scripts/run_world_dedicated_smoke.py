import argparse,os,pathlib,subprocess,time,signal,json,re,xml.etree.ElementTree as ET
ap=argparse.ArgumentParser()
ap.add_argument("--server",required=True)
ap.add_argument("--profile",required=True)
ap.add_argument("--ids",required=True)
ap.add_argument("--seconds",type=int,default=18)
ap.add_argument("--out",required=True)
a=ap.parse_args()
server=pathlib.Path(a.server); out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
ids=[x for x in a.ids.split(",") if x]

cfg=server/"config_player.xml"
if cfg.exists():
    try:
        tree=ET.parse(cfg); root=tree.getroot()
    except Exception:
        root=ET.Element("config",{"language":"English"}); tree=ET.ElementTree(root)
else:
    root=ET.Element("config",{"language":"English"}); tree=ET.ElementTree(root)
cp=root.find("contentpackages")
if cp is not None:root.remove(cp)
cp=ET.SubElement(root,"contentpackages")
ET.SubElement(cp,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
reg=ET.SubElement(cp,"regularpackages")
for wid in ids:
    ET.SubElement(reg,"package",{"path":f"LocalMods/{wid}/filelist.xml","enabled":"true"})
ET.indent(tree,space="  ")
tree.write(cfg,encoding="utf-8",xml_declaration=True)

exe=server/"DedicatedServer"
log=out/(a.profile+".log")
env=os.environ.copy();env["DOTNET_SYSTEM_GLOBALIZATION_INVARIANT"]="1"
with log.open("w",encoding="utf-8",errors="replace") as f:
    p=subprocess.Popen([str(exe)],cwd=server,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT,text=True,env=env)
    deadline=time.time()+a.seconds
    while p.poll() is None and time.time()<deadline:time.sleep(0.5)
    if p.poll() is None:
        try:
            if p.stdin:p.stdin.write("exit\n");p.stdin.flush()
        except Exception:pass
        time.sleep(2)
    if p.poll() is None:p.terminate()
    try:p.wait(timeout=4)
    except subprocess.TimeoutExpired:p.kill();p.wait()

text=log.read_text(encoding="utf-8",errors="replace")
lines=text.splitlines()
severe=[]
for line in lines:
    low=line.lower()
    if any(k in low for k in ["exception","fatal","error in content package","could not find","failed to load","not found in content package","duplicate identifier"]):
        severe.append(line[:1200])
report={
 "profile":a.profile,"ids":ids,"server_started":("server started" in text.lower()),
 "line_count":len(lines),"severe_count":len(severe),"severe":severe[:200],
 "tail":lines[-120:]
}
(out/(a.profile+".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
