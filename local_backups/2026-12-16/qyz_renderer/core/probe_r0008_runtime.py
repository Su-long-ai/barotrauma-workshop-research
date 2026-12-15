#!/usr/bin/env python3
import json,pathlib,re,threading,time,sys,shutil
from winpty import PtyProcess

root=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
out=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop\r0008_runtime_probe")
sub_name="QYZ OMEGA R0008 RUNTIME"
save_name="qyz-r0008-runtime-probe"
test_sub=root/"Submarines"/"QYZ-OMEGA-R0008-RUNTIME.sub"
moddir=root/"LocalMods"/"QYZRuntimeProbe"
cfg=root/"config_player.xml"
cfg_backup=cfg.read_bytes()

moddir.mkdir(parents=True,exist_ok=True)
shutil.copy2(test_sub,moddir/"QYZ-OMEGA-R0008-RUNTIME.sub")
(moddir/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ Runtime Probe" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA-R0008-RUNTIME.sub" />\n'
    '</contentpackage>\n',
    encoding="utf-8"
)
cfg_text=cfg_backup.decode("utf-8-sig")
needle="    </regularpackages>"
inject='      <!--QYZ Runtime Probe-->\n      <package path="LocalMods/QYZRuntimeProbe/filelist.xml" />\n'
if "LocalMods/QYZRuntimeProbe/filelist.xml" not in cfg_text:
    if needle not in cfg_text:
        raise RuntimeError("regularpackages closing tag not found")
    cfg_text=cfg_text.replace(needle,inject+needle,1)
    cfg.write_text(cfg_text,encoding="utf-8")

p=None
buf=[];lock=threading.Lock();stop=False
try:
    p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,100))
    def reader():
        while not stop and p.isalive():
            try:
                s=p.read(8192)
                if s:
                    with lock:
                        buf.append(s)
                        live="".join(buf)
                    out.with_suffix(".live.txt").write_text(live,encoding="utf-8",errors="replace")
            except Exception:
                break
    threading.Thread(target=reader,daemon=True).start()

    def snap():
        with lock:return "".join(buf)
    def wait_for(rx,timeout=60,start=0):
        end=time.time()+timeout;r=re.compile(rx,re.I)
        while time.time()<end and p.isalive():
            if r.search(snap()[start:]):return True
            time.sleep(.2)
        return bool(r.search(snap()[start:]))
    def send(s,delay=1.0):
        with lock:buf.append("\n>>> "+s+"\n")
        p.write(s+"\r\n");time.sleep(delay)

    server_started=wait_for(r"Server started",180)
    selection_confirmed=False
    round_started=False
    if server_started:
        start=len(snap())
        send(f'sub "{sub_name}"',1.5)
        selection_confirmed=wait_for(r"Selected sub:\s*QYZ OMEGA R0008 RUNTIME",15,start)
        if selection_confirmed:
            send("gamemode campaign",1.0)
            if wait_for(r"Do you want to start a new campaign",12):
                send("y",.6)
            if wait_for(r"Enter a save name",12):
                send(save_name,1.0)
            round_started=wait_for(r"Round started\.",150)
            if round_started:
                time.sleep(8)
                send("endgame",3.0)
        send("exit",1.0)

    time.sleep(1);stop=True
    try:
        if p.isalive():p.terminate(force=True)
    except Exception:pass
    text=snap()
    out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
    clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text)
    lines=clean.splitlines()
    pat=r"Failed to load the submarine|Failed to load submarine|submarine file might be corrupted|Object reference not set|Unhandled Exception|Fatal Error|Could not find .*prefab|not found in any content package|error in content package|failed to load content|Exception:"
    errors=[x for x in lines if re.search(pat,x,re.I)]
    selected=[x for x in lines if re.search(r"Selected sub|QYZ OMEGA R0008 RUNTIME",x,re.I)]
    report={
      "server_started":server_started,
      "selection_confirmed":selection_confirmed,
      "round_started":round_started,
      "selected_lines":selected[-30:],
      "hard_errors":errors[-200:],
      "pass":bool(server_started and selection_confirmed and round_started and not errors)
    }
    out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=True,indent=2))
    rc=0 if report["pass"] else 2
finally:
    stop=True
    try:
        if p is not None and p.isalive():p.terminate(force=True)
    except Exception:pass
    cfg.write_bytes(cfg_backup)

sys.exit(rc)
