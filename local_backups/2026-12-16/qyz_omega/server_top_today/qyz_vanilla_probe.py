from winpty import PtyProcess
import time,re,pathlib,subprocess
ROOT=pathlib.Path(r"D:\qyz_r25_server_iso")
subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",
r"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {$_.Path -eq 'D:\qyz_r25_server_iso\DedicatedServer.exe'}; if($q){$q|Stop-Process -Force}; Start-Sleep -Milliseconds 300"],
stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
p=PtyProcess.spawn(str(ROOT/"DedicatedServer.exe"),cwd=str(ROOT),dimensions=(220,90))
out=[]
end=time.time()+75
started=False
while time.time()<end and p.isalive():
    try:
        s=p.read(8192)
        if s:
            out.append(s)
            if re.search(r"Server started",''.join(out),re.I):
                started=True
                break
    except Exception:
        time.sleep(.1)
try:
    p.write("exit\r\n")
    time.sleep(.8)
except: pass
try:
    if p.isalive(): p.terminate(force=True)
except: pass
txt=''.join(out)
(ROOT/"qyz_vanilla_probe.log").write_text(txt,encoding="utf-8",errors="replace")
print("STARTED",started)
print(txt[-12000:])
