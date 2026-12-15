#!/usr/bin/env python3
import ctypes,json,os,pathlib,re,subprocess,sys,threading,time
import psutil
from winpty import PtyProcess

server_root=pathlib.Path(sys.argv[1])
client_root=pathlib.Path(sys.argv[2])
out=pathlib.Path(sys.argv[3])
phase=sys.argv[4]
save_name=sys.argv[5] if len(sys.argv)>5 else "qyz-r0008-g6"
sub_name=os.environ.get("QYZ_G6_SUB_NAME","QYZ OMEGA R0008 G6")
campaign_seed=os.environ.get("QYZ_G6_CAMPAIGN_SEED","QYZR0008G6-01")
out.parent.mkdir(parents=True,exist_ok=True)
stage_path=out.parent/(out.stem+".stage.json")
stage_state={"phase":phase,"stage":"init","updated_at":time.time()}
def mark_stage(stage, **extra):
    stage_state.update(extra)
    stage_state["stage"]=stage
    stage_state["updated_at"]=time.time()
    stage_path.write_text(json.dumps(stage_state,ensure_ascii=False,indent=2),encoding="utf-8")

mark_stage("spawn_server")
server=PtyProcess.spawn(str(server_root/"DedicatedServer.exe"),cwd=str(server_root),dimensions=(240,100))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and server.isalive():
        try:
            s=server.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception as e:
            with lock:buf.append("\n[server-reader "+repr(e)+"]\n")
            break
threading.Thread(target=reader,daemon=True).start()

def snap():
    with lock:return "".join(buf)
def clean(s):
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I|re.S)
    while time.time()<end and server.isalive():
        if r.search(clean(snap()[start:])):return True
        time.sleep(.25)
    return bool(r.search(clean(snap()[start:])))
def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    server.write(cmd+"\r\n");time.sleep(delay)
def run_and_slice(cmd,delay=1.0):
    start=len(snap());send(cmd,delay);return clean(snap()[start:])

def get_connect_target():
    settings=(server_root/"serversettings.xml").read_text(encoding="utf-8-sig",errors="replace")
    pm=re.search(r'\bport="(\d+)"',settings,re.I)
    nm=re.search(r'\bServerName="([^"]*)"',settings,re.I)
    if not pm: raise RuntimeError("server port not found in serversettings.xml")
    return (nm.group(1) if nm else "QYZ R0008 G6"),int(pm.group(1))

connect_server_name,connect_port=get_connect_target()

class PsutilClientHandle:
    def __init__(self, proc):
        self._proc=proc
        self.pid=proc.pid
    def poll(self):
        try:
            if not self._proc.is_running() or self._proc.status()==psutil.STATUS_ZOMBIE:
                try:return self._proc.wait(timeout=0)
                except Exception:return 0
            return None
        except psutil.Error:
            return 0
    def terminate(self):
        try:self._proc.terminate()
        except psutil.Error:pass
    def kill(self):
        try:self._proc.kill()
        except psutil.Error:pass
    def wait(self, timeout=None):
        return self._proc.wait(timeout=timeout)

def minimize_pid(pid):
    if os.name!="nt": return
    user32=ctypes.windll.user32
    SW_MINIMIZE=6
    @ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
    def cb(hwnd,lparam):
        target=ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd,ctypes.byref(target))
        if target.value==pid and user32.IsWindowVisible(hwnd):
            user32.ShowWindow(hwnd,SW_MINIMIZE)
        return True
    user32.EnumWindows(cb,0)

def launch_client():
    exe=client_root/"Barotrauma.exe"
    if not exe.exists():
        xs=list(client_root.rglob("Barotrauma.exe"))
        if len(xs)!=1:raise RuntimeError("Barotrauma.exe not uniquely found")
        exe=xs[0]
    mode=os.environ.get("QYZ_G6_CLIENT_LAUNCH","direct").strip().lower()
    endpoint=f"[::1]:{connect_port}"
    if mode=="steam":
        steam=pathlib.Path(r"D:\Steam\steam.exe")
        if not steam.exists(): raise RuntimeError("Steam executable not found")
        before={p.pid for p in psutil.process_iter(["name"]) if (p.info.get("name") or "").lower()=="barotrauma.exe"}
        subprocess.Popen(
            [str(steam),"-applaunch","602960","-connect",connect_server_name,endpoint,
             "-username","QYZR0008G6","-skipintro"],
            cwd=str(steam.parent),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL
        )
        end=time.time()+75
        while time.time()<end:
            for p in psutil.process_iter(["pid","name"]):
                if (p.info.get("name") or "").lower()=="barotrauma.exe" and p.pid not in before:
                    time.sleep(1.5)
                    minimize_pid(p.pid)
                    mark_stage("steam_client_spawned",client_pid=p.pid,endpoint=endpoint)
                    return PsutilClientHandle(p)
            time.sleep(.4)
        raise RuntimeError("Steam launch did not create a new Barotrauma.exe process")
    env=os.environ.copy()
    client_stdout=(out.parent/(out.stem+".client.stdout.txt")).open("wb")
    client_stderr=(out.parent/(out.stem+".client.stderr.txt")).open("wb")
    startupinfo=None
    if os.name=="nt":
        startupinfo=subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 6
    return subprocess.Popen(
        [str(exe),"-connect",connect_server_name,endpoint,"-username","QYZR0008G6","-skipintro"],
        cwd=str(exe.parent),env=env,
        stdout=client_stdout,stderr=client_stderr,
        startupinfo=startupinfo
    )

def wait_client_connected(client,timeout=90):
    end=time.time()+timeout
    evidence=[]
    while time.time()<end and server.isalive():
        delta=run_and_slice("clientlist",.6)
        if delta:evidence.extend(delta.splitlines())
        if re.search(r"-\s*\d+:\s*QYZR0008G6",delta,re.I):return True,evidence
        if client.poll() is not None:return False,evidence
        time.sleep(.8)
    return False,evidence

status_rx=re.compile(
    r"\[QYZ G6 Harness\] STATUS current=(.*?) "
    r"(?:currentId=.*? currentIndex=\S+ )?"
    r"selected=(.*?) "
    r"(?:selectedId=.*? selectedIndex=\S+ )?"
    r"transition=(\S+) nextSeed=(.*?) sub=(.*?) "
    r"(?:subPath=.*? )?"
    r"atStart=(\S+) atEnd=(\S+) connected=(\d+) alive=(\d+)",
    re.I)

def get_status(timeout=15,require_alive=False):
    end=time.time()+timeout;seen=[]
    while time.time()<end and server.isalive():
        delta=run_and_slice("qyzg6status",.8)
        for line in delta.splitlines():
            m=status_rx.search(line)
            if m:
                rec={"current":m.group(1).strip(),"selected":m.group(2).strip(),"transition":m.group(3),
                     "next_seed":m.group(4).strip(),"sub":m.group(5).strip(),"at_start":m.group(6),
                     "at_end":m.group(7),"connected":int(m.group(8)),"alive":int(m.group(9)),"line":line.strip()}
                seen.append(rec)
                if not require_alive or rec["alive"]>=1:return rec,seen
        time.sleep(.7)
    return (seen[-1] if seen else None),seen

def ensure_witness(timeout=20):
    st,seen=get_status(timeout=5,require_alive=False)
    if st and st.get("connected",0)>=1 and st.get("alive",0)>=1:
        return st,seen,False
    run_and_slice("qyzg6bindwitness",1.0)
    st2,seen2=get_status(timeout=timeout,require_alive=True)
    return st2,seen+seen2,True

def start_new_campaign():
    send(f'sub "{sub_name}"',1.5)
    if not wait_for(r"Selected sub:\s*"+re.escape(sub_name),15): return False
    send(f'seed "{campaign_seed}"',1.0)
    send("gamemode campaign",1.0)
    wait_for(r"Do you want to start a new campaign",12)
    send("y",.6)
    wait_for(r"Enter a save name",12)
    send(save_name,1.5)
    return wait_for(r"Submarine:\s*"+re.escape(sub_name),150) and wait_for(r"Round started\.",150)

def load_campaign():
    send("gamemode campaign",1.0)
    wait_for(r"Do you want to start a new campaign",12)
    send("n",.6)
    if not wait_for(r"Saved campaigns:",15):return False
    listing=clean(snap())
    target=(save_name+".save").lower()
    selected_index=None
    for line in listing.splitlines():
        if target in line.lower():
            m=re.search(r"^\s*(\d+)\.\s+.*"+re.escape(save_name)+r"\.save\s*$",line,re.I)
            if m:
                selected_index=int(m.group(1));break
    if selected_index is None:return False
    base=len(snap());send(str(selected_index),.8)
    if not wait_for(r"Campaign loaded!",150,base):return False
    if not wait_for(r"Submarine:\s*"+re.escape(sub_name),150,base):return False
    return wait_for(r"Round started\.",150,base)

def end_station_and_start_travel():
    before=len(snap());send("endgame",4.0)
    if not wait_for(r"Round ended\.",90,before): return False
    base=len(snap());send("start",1.0)
    if not wait_for(r"Submarine:\s*"+re.escape(sub_name),150,base): return False
    return wait_for(r"Round started\.",150,base)

def arrive_and_transition():
    send("enablecheats",.6)
    send("teleportsub endoutpost",4.0)
    st=None;hist=[]
    end=time.time()+35
    while time.time()<end:
        st,seen=get_status(timeout=4,require_alive=True);hist+=seen
        if st and st["transition"].lower()=="progresstonextlocation":break
        time.sleep(.7)
    if not st or st["transition"].lower()!="progresstonextlocation":
        return False,st,hist,None
    before=len(snap());send("qyzg6transition",1.0)
    transitioned=wait_for(r"Round started\.",150,before)
    after,seen=get_status(timeout=25,require_alive=True);hist+=seen
    return transitioned,st,hist,after

server_started=wait_for(r"Server started",180)
mark_stage("server_ready" if server_started else "server_start_failed",server_started=server_started)
client=None;client_connected=False;client_evidence=[];statuses=[];events=[];client_started_at=time.time();client_exit_code=None
campaign_ok=False;phase_ok=False
try:
    if server_started:
        mark_stage("launch_client",connect_server_name=connect_server_name,connect_port=connect_port,endpoint=f"[::1]:{connect_port}")
        client=launch_client()
        client_started_at=time.time()
        mark_stage("wait_client_connected",client_pid=client.pid)
        client_connected,client_evidence=wait_client_connected(client,180)
        mark_stage("client_connected" if client_connected else "client_connect_timeout",
                   client_connected=client_connected,client_exit_code=client.poll())
    if server_started and client_connected:
        mark_stage("campaign_begin",campaign_phase=phase)
        if phase=="create_ab":
            mark_stage("start_new_campaign")
            campaign_ok=start_new_campaign()
            mark_stage("campaign_started" if campaign_ok else "campaign_start_failed",campaign_ok=campaign_ok)
            st,seen,bound=ensure_witness(timeout=35);statuses+=seen
            events.append("witness_bound="+str(bound))
            if campaign_ok and st and st["alive"]>=1:
                send("enablecheats",.5)
                run_and_slice("money 1234",.6)
                money_a=run_and_slice("showmoney",.7)
                run_and_slice('spawnitem "wrench" cargo 1',.8)
                run_and_slice('spawnitem "fuelrod" cargo 2',.8)
                sel=run_and_slice("qyzg6selectnext",1.0);events.append(sel)
                selected,seen=get_status(timeout=12,require_alive=True);statuses+=seen
                origin=selected["current"] if selected else None
                destination=selected["selected"] if selected else None
                travel=end_station_and_start_travel()
                travel_st,seen=get_status(timeout=35,require_alive=True);statuses+=seen
                transitioned,arrival_st,hist,after=arrive_and_transition() if travel else (False,None,[],None)
                statuses+=hist
                if after:statuses.append(after)
                money_b=run_and_slice("showmoney",.7)
                events += [money_a,money_b]
                phase_ok=bool(travel and transitioned and origin and destination and after and after["current"]!=origin and after["alive"]>=1)
        elif phase=="reload_bc":
            mark_stage("load_campaign")
            campaign_ok=load_campaign()
            mark_stage("campaign_loaded" if campaign_ok else "campaign_load_failed",campaign_ok=campaign_ok)
            st,seen,bound=ensure_witness(timeout=35);statuses+=seen
            events.append("witness_bound="+str(bound))
            if campaign_ok and st and st["alive"]>=1:
                origin=st["current"]
                money_b0=run_and_slice("showmoney",.7)
                sel=run_and_slice("qyzg6selectnext",1.0);events.append(sel)
                selected,seen=get_status(timeout=12,require_alive=True);statuses+=seen
                destination=selected["selected"] if selected else None
                travel=end_station_and_start_travel()
                travel_st,seen=get_status(timeout=35,require_alive=True);statuses+=seen
                transitioned,arrival_st,hist,after=arrive_and_transition() if travel else (False,None,[],None)
                statuses+=hist
                if after:statuses.append(after)
                money_c=run_and_slice("showmoney",.7)
                events += [money_b0,money_c]
                phase_ok=bool(travel and transitioned and destination and after and after["current"]!=origin and after["alive"]>=1)
        elif phase=="reload_c":
            mark_stage("load_campaign")
            campaign_ok=load_campaign()
            mark_stage("campaign_loaded" if campaign_ok else "campaign_load_failed",campaign_ok=campaign_ok)
            st,seen,bound=ensure_witness(timeout=40);statuses+=seen
            events.append("witness_bound="+str(bound))
            money_c=run_and_slice("showmoney",.7) if st else ""
            events.append(money_c)
            phase_ok=bool(campaign_ok and st and st["alive"]>=1)
        else:
            raise RuntimeError("unknown phase "+phase)
finally:
    if server.isalive():
        try:send("exit",1.0)
        except Exception:pass
    if client is not None:
        client_exit_code=client.poll()
        if client_exit_code is None:
            client.terminate()
            try:client_exit_code=client.wait(10)
            except subprocess.TimeoutExpired:
                client.kill()
                try:client_exit_code=client.wait(5)
                except Exception:client_exit_code=None
    time.sleep(1);stop=True
    try:
        if server.isalive():server.terminate(force=True)
    except Exception:pass

text=snap();out.with_suffix(".server.txt").write_text(text,encoding="utf-8",errors="replace")
cl=clean(text);lines=cl.splitlines()
hard=[x for x in lines if re.search(
    r"Unhandled Exception|Fatal Error|crash report|InvalidOperationException|Object reference not set|Failed to load the submarine|submarine file might be corrupted|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",
    x,re.I)]
harness=[x for x in lines if "[QYZ G6 Harness]" in x]
client_logs=[]
try:
    roots=[client_root]
    localapp=os.environ.get("LOCALAPPDATA")
    if localapp:
        roots.append(pathlib.Path(localapp)/"Daedalic Entertainment GmbH"/"Barotrauma")
    seen=set()
    for root in roots:
        if not root.exists(): continue
        for p in root.rglob("*.log"):
            try:
                st=p.stat()
                if st.st_mtime < client_started_at-5: continue
                key=str(p.resolve()).lower()
                if key in seen: continue
                seen.add(key)
                body=p.read_text(encoding="utf-8",errors="replace")
                client_logs.append({"path":str(p),"mtime":st.st_mtime,"tail":body[-12000:]})
            except Exception as e:
                client_logs.append({"path":str(p),"error":repr(e)})
    client_logs=sorted(client_logs,key=lambda x:x.get("mtime",0))[-20:]
except Exception as e:
    client_logs=[{"collector_error":repr(e)}]

report={
 "phase":phase,"campaign_seed":campaign_seed,"sub_name":sub_name,"connect_server_name":connect_server_name,"connect_port":connect_port,"server_started":server_started,"client_connected":client_connected,
 "client_exit_code":client_exit_code,
 "campaign_ok":campaign_ok,"phase_ok":phase_ok,
 "client_list_evidence":client_evidence[-80:],"statuses":statuses[-120:],
 "harness_lines":harness[-160:],"events":[x[-5000:] for x in events],
 "client_logs":client_logs,
 "hard_errors":hard[-300:]
}
report["pass"]=bool(server_started and client_connected and campaign_ok and phase_ok and not hard)
mark_stage("complete" if report["pass"] else "failed",
           pass_value=report["pass"],campaign_ok=campaign_ok,phase_ok=phase_ok,
           client_connected=client_connected,hard_error_count=len(hard))
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
