#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True)
composition_expected=sys.argv[3] if len(sys.argv)>3 else "701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155"
target="killxenoqueen"
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,100))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            x=p.read(8192)
            if x:
                with lock:buf.append(x)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def clean(x):return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",x)
def wait(rx,timeout=60,start=0):
    rr=re.compile(rx,re.I|re.S);end=time.time()+timeout
    while time.time()<end and p.isalive():
        if rr.search(clean(snap()[start:])):return True
        time.sleep(.2)
    return bool(rr.search(clean(snap()[start:])))
def send(cmd,delay=.7):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)
def lua(src,delay=.8):
    send("lua "+" ".join(x.strip() for x in src.splitlines() if x.strip()),delay)

started=wait(r"Server started",90);round_started=False;probe_error=None
if started:
    try:
        send("enablecheats",.5);send("gamemode 1",.5);send("difficulty 100",.5)
        send("mission Monster",1);send("sub Dugong",1)
        m=len(snap());send("start",1)
        round_started=wait(r"Round started|Starting (?:a )?round",120,m)
        if not round_started:raise RuntimeError("round did not start")
        lua(r"""
qyzAvpExact=nil;
Hook.Add('think','QYZ.AVP.G8.ExactUpdate',function()
  if qyzAvpExact~=nil then pcall(function() qyzAvpExact.Update(0.0166667) end) end
end);
local found=false;
for mp in MissionPrefab.Prefabs do
  if tostring(mp.Identifier)=='killxenoqueen' then
    found=true;
    print('QYZ_AVP_PREFAB|id='..tostring(mp.Identifier)..'|type='..tostring(mp.Type)..'|common='..tostring(mp.Commonness)..'|END')
  end
end
print('QYZ_AVP_PREFAB_FOUND|'..tostring(found)..'|END')
""",1)
        m=len(snap())
        lua(r"""
local targetp=nil;local carrier=nil;
for mp in MissionPrefab.Prefabs do if tostring(mp.Identifier)=='killxenoqueen' then targetp=mp;break end end;
for mm in Game.GameSession.Missions do carrier=mm;break end;
if targetp==nil then print('QYZ_AVP_START|ok=false|reason=no_target|END')
elseif carrier==nil then print('QYZ_AVP_START|ok=false|reason=no_carrier|END')
else
 local ok,err=pcall(function()
   qyzAvpExact=targetp.Instantiate(carrier.Locations,Submarine.MainSub);
   qyzAvpExact.Start(Level.Loaded)
 end);
 local st='nil';pcall(function() st=tostring(qyzAvpExact.State) end);
 print('QYZ_AVP_START|ok='..tostring(ok)..'|state='..st..'|err='..tostring(err)..'|END')
end
""",1)
        if not wait(r"QYZ_AVP_START\|",30,m):raise RuntimeError("AVP exact start receipt missing")
        for _ in range(6):
            send("killmonsters",1);time.sleep(7)
            lua(r"""
if qyzAvpExact==nil then print('QYZ_AVP_STATE|none|END')
else
 local st='nil';local done='nil';local failed='nil';
 pcall(function() st=tostring(qyzAvpExact.State) end);
 pcall(function() done=tostring(qyzAvpExact.Completed) end);
 pcall(function() failed=tostring(qyzAvpExact.Failed) end);
 print('QYZ_AVP_STATE|id=killxenoqueen|state='..st..'|completed='..done..'|failed='..failed..'|END')
end
""",.7)
    except Exception as e:probe_error=repr(e)
    finally:
        send("exit",.5)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
raw=snap();out.with_suffix(".txt").write_text(raw,encoding="utf-8",errors="replace")
lines=clean(raw).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
pref=[x for x in lines if "QYZ_AVP_PREFAB|" in x]
starts=[x for x in lines if "QYZ_AVP_START|" in x]
states=[x for x in lines if "QYZ_AVP_STATE|id=killxenoqueen|" in x]
progress=[]
for x in states:
    m=re.search(r"state=(\d+)",x)
    if m:progress.append(int(m.group(1)))
rec={
 "schema":"qyz.b1-final.avp-g4-native.v1",
 "composition_expected":composition_expected,
 "transport":"native LuaCs debug-console lua command; no injected ContentPackage",
 "target":target,"server_started":started,"round_started":round_started,"probe_error":probe_error,
 "prefab_receipts":pref[-20:],"start_receipts":starts[-20:],"state_receipts":states[-50:],
 "max_state":max(progress) if progress else None,"hard_errors":hard[-100:]
}
rec["pass"]=bool(started and round_started and not probe_error and pref and
                 any("ok=true" in x.lower() and "state=0" in x.lower() for x in starts) and
                 progress and max(progress)>=1 and not hard)
out.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in rec.items() if k not in {"prefab_receipts","start_receipts","state_receipts","hard_errors"}},indent=2))
raise SystemExit(0 if rec["pass"] else 2)
