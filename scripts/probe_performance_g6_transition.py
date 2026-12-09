#!/usr/bin/env python3
import json,os,pathlib,re,subprocess,sys,threading,time
from winpty import PtyProcess

server_root=pathlib.Path(sys.argv[1])
client_root=pathlib.Path(sys.argv[2])
out=pathlib.Path(sys.argv[3])
phase=sys.argv[4]
save_name=sys.argv[5] if len(sys.argv)>5 else "qyz-fm-g6"
campaign_seed=os.environ.get("QYZ_G6_CAMPAIGN_SEED","QYZG6V1-01")
out.parent.mkdir(parents=True,exist_ok=True)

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

def launch_client():
    exe=client_root/"Barotrauma.exe"
    if not exe.exists():
        xs=list(client_root.rglob("Barotrauma.exe"))
        if len(xs)!=1:raise RuntimeError("Barotrauma.exe not uniquely found")
        exe=xs[0]
    env=os.environ.copy()
    env["SDL_AUDIODRIVER"]="dummy"
    env["FNA_AUDIO_DISABLE_SOUND"]="1"
    return subprocess.Popen(
        [str(exe),"-connect","QYZ Performance G6","127.0.0.1:27015","-username","QYZPERFG6","-skipintro"],
        cwd=str(exe.parent),env=env,
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL
    )

def wait_client_connected(client,timeout=180):
    end=time.time()+timeout
    evidence=[]
    while time.time()<end and server.isalive():
        delta=run_and_slice("clientlist",.6)
        if delta:evidence.extend(delta.splitlines())
        if re.search(r"-\s*\d+:\s*QYZPERFG6",delta,re.I):return True,evidence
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
    send('sub "[LRSS] D-15歼星舰"',1.5)
    send(f'seed "{campaign_seed}"',1.0)
    send("gamemode campaign",1.0)
    wait_for(r"Do you want to start a new campaign",12)
    send("y",.6)
    wait_for(r"Enter a save name",12)
    send(save_name,1.5)
    return wait_for(r"Campaign started!",80) and wait_for(r"Round started\.",120)

def load_campaign():
    send("gamemode campaign",1.0)
    wait_for(r"Do you want to start a new campaign",12)
    send("n",.6)
    if not wait_for(r"Saved campaigns:",15):return False
    send("0",.8)
    if not wait_for(r"Campaign loaded!",150):return False
    base=len(snap())
    if re.search(r"Starting a new round",clean(snap())[-6000:],re.I):
        return wait_for(r"Round started\.",120,base)
    send("start",1.0)
    return wait_for(r"Round started\.",120,base)

def end_station_and_start_travel():
    before=len(snap());send("endgame",5.0)
    send("start",1.0)
    return wait_for(r"Round started\.",120,before)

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
client=None;client_connected=False;client_evidence=[];statuses=[];events=[];client_started_at=time.time();client_exit_code=None
campaign_ok=False;phase_ok=False
try:
    if server_started:
        client=launch_client()
        client_connected,client_evidence=wait_client_connected(client,180)
    if server_started and client_connected:
        if phase=="create_ab":
            campaign_ok=start_new_campaign()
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
            campaign_ok=load_campaign()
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
            campaign_ok=load_campaign()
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
    r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",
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
 "phase":phase,"campaign_seed":campaign_seed,"server_started":server_started,"client_connected":client_connected,
 "client_exit_code":client_exit_code,
 "campaign_ok":campaign_ok,"phase_ok":phase_ok,
 "client_list_evidence":client_evidence[-80:],"statuses":statuses[-120:],
 "harness_lines":harness[-160:],"events":[x[-5000:] for x in events],
 "client_logs":client_logs,
 "hard_errors":hard[-300:]
}
report["pass"]=bool(server_started and client_connected and campaign_ok and phase_ok and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
