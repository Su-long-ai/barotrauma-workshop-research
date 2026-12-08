#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

server_root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
phase=sys.argv[3]
save_name=sys.argv[4] if len(sys.argv)>4 else "qyz-fm-g6h"
sub_name=sys.argv[5] if len(sys.argv)>5 else "[LRSS] D-15歼星舰"
path_token=sys.argv[6] if len(sys.argv)>6 else ""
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

status_rx=re.compile(
    r"\[QYZ G6 Harness\] STATUS current=(.*?) currentId=(.*?) currentIndex=(-?\d+) "
    r"selected=(.*?) selectedId=(.*?) selectedIndex=(-?\d+) transition=(\S+) "
    r"nextSeed=(.*?) sub=(.*?) subPath=(.*?) atStart=(\S+) atEnd=(\S+) connected=(\d+) alive=(\d+)",
    re.I)

def get_status(timeout=15):
    end=time.time()+timeout;seen=[]
    while time.time()<end and server.isalive():
        delta=run_and_slice("qyzg6status",.65)
        for line in delta.splitlines():
            m=status_rx.search(line)
            if m:
                rec={"current":m.group(1).strip(),"current_id":m.group(2).strip(),"current_index":int(m.group(3)),
                     "selected":m.group(4).strip(),"selected_id":m.group(5).strip(),"selected_index":int(m.group(6)),
                     "transition":m.group(7),"next_seed":m.group(8).strip(),"sub":m.group(9).strip(),
                     "sub_path":m.group(10).strip(),"at_start":m.group(11),"at_end":m.group(12),
                     "connected":int(m.group(13)),"alive":int(m.group(14)),"line":line.strip()}
                rec["current_key"]=f'{rec["current_index"]}:{rec["current_id"]}'
                rec["selected_key"]=f'{rec["selected_index"]}:{rec["selected_id"]}'
                seen.append(rec)
                return rec,seen
        time.sleep(.6)
    return (seen[-1] if seen else None),seen

def start_new_campaign():
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.5)
    send("gamemode campaign",1.0)
    if not wait_for(r"Do you want to start a new campaign",12):return False
    send("y",.6)
    if not wait_for(r"Enter a save name",12):return False
    send(save_name,1.5)
    return wait_for(r"Campaign started!",90) and wait_for(r"Round started\.",120)

def load_campaign():
    send("gamemode campaign",1.0)
    if not wait_for(r"Do you want to start a new campaign",12):return False
    send("n",.6)
    if not wait_for(r"Saved campaigns:",15):return False
    send("0",.8)
    if not wait_for(r"Campaign loaded!",90):return False
    base=len(snap())
    time.sleep(1)
    tail=clean(snap())[-10000:]
    if re.search(r"Starting a new round",tail,re.I):
        return wait_for(r"Round started\.",120,base)
    send("start",1.0)
    return wait_for(r"Round started\.",120,base)

def bind_network_witness(timeout=70):
    deadline=time.time()+timeout;history=[];last_delta=""
    while time.time()<deadline and server.isalive():
        st,seen=get_status(timeout=4);history+=seen
        if st and st["connected"]>0:
            last_delta=run_and_slice("qyzg6bindwitness",1.0)
            st2,seen2=get_status(timeout=5);history+=seen2
            if "WITNESS_BOUND" in last_delta and st2 and st2["connected"]>0 and st2["alive"]>0:
                return True,st2,history,last_delta
        time.sleep(.8)
    return False,(history[-1] if history else None),history,last_delta

def save_now():
    delta=run_and_slice("qyzg6save",1.2)
    return "[QYZ G6 Harness] SAVE path=" in delta,delta

def select_next():
    delta=run_and_slice("qyzg6selectnext",1.0)
    st,seen=get_status(timeout=12)
    return st,seen,delta

def depart_station_start_travel():
    st,seen=get_status(timeout=15)
    if not st or st["transition"].lower()!="leavelocation":
        return False,st,seen
    before=len(snap())
    run_and_slice("qyzg6transition",1.0)
    ok=wait_for(r"Round started\.",150,before)
    after,seen2=get_status(timeout=25)
    seen+=seen2
    return ok,after,seen
def force_arrival_and_transition():
    witness_ok,witness_st,witness_hist,witness_delta=bind_network_witness()
    hist=list(witness_hist)
    if not witness_ok:
        return False,None,hist,None
    send("enablecheats",.5)
    run_and_slice("teleportsub endoutpost",4.0)
    ready=None
    deadline=time.time()+40
    while time.time()<deadline:
        st,seen=get_status(timeout=4);hist+=seen
        if st and st["transition"].lower()=="progresstonextlocation":
            ready=st;break
        time.sleep(.6)
    if ready is None:return False,None,hist,None
    before=len(snap())
    req=run_and_slice("qyzg6transition",1.0)
    transitioned=wait_for(r"Round started\.",150,before)
    after,seen=get_status(timeout=25);hist+=seen
    return transitioned,ready,hist,after

server_started=wait_for(r"Server started",70)
campaign_ok=False;phase_ok=False;statuses=[];events=[];origin=destination=final=None
save_ok=False
try:
    if server_started:
        if phase=="create_ab":
            campaign_ok=start_new_campaign()
            st,seen=get_status(timeout=30);statuses+=seen
            witness_ok,witness_st,witness_seen,witness_delta=bind_network_witness();statuses+=witness_seen;events.append(witness_delta)
            if campaign_ok and st and witness_ok:
                st=witness_st or st
                origin=st["current_key"]
                send("enablecheats",.4)
                events.append(run_and_slice("money 1234",.6))
                events.append(run_and_slice('spawnitem "scp_smg9mp" cargo 1',.8))
                events.append(run_and_slice('spawnitem "scp_556mag" cargo 2',.8))
                selected,seen,sel=select_next();statuses+=seen;events.append(sel)
                destination=selected["selected_key"] if selected else None
                travel,travel_st,seen=depart_station_start_travel();statuses+=seen
                if travel_st:statuses.append(travel_st)
                transitioned,ready,hist,after=force_arrival_and_transition() if travel else (False,None,[],None)
                statuses+=hist
                if after:statuses.append(after)
                final=after["current_key"] if after else None
                save_ok,sd=save_now() if after else (False,"");events.append(sd)
                events.append(run_and_slice("showmoney",.7))
                phase_ok=bool(travel and transitioned and origin and destination and final and final!=origin and save_ok)
        elif phase=="reload_bc":
            campaign_ok=load_campaign()
            st,seen=get_status(timeout=30);statuses+=seen
            witness_ok,witness_st,witness_seen,witness_delta=bind_network_witness();statuses+=witness_seen;events.append(witness_delta)
            if campaign_ok and st and witness_ok:
                st=witness_st or st
                origin=st["current_key"]
                events.append(run_and_slice("showmoney",.7))
                selected,seen,sel=select_next();statuses+=seen;events.append(sel)
                destination=selected["selected"] if selected else None
                travel,travel_st,seen=depart_station_start_travel();statuses+=seen
                if travel_st:statuses.append(travel_st)
                transitioned,ready,hist,after=force_arrival_and_transition() if travel else (False,None,[],None)
                statuses+=hist
                if after:statuses.append(after)
                final=after["current_key"] if after else None
                save_ok,sd=save_now() if after else (False,"");events.append(sd)
                events.append(run_and_slice("showmoney",.7))
                phase_ok=bool(travel and transitioned and destination and final and final!=origin and save_ok)
        elif phase=="reload_c":
            campaign_ok=load_campaign()
            st,seen=get_status(timeout=35);statuses+=seen
            witness_ok,witness_st,witness_seen,witness_delta=bind_network_witness();statuses+=witness_seen;events.append(witness_delta)
            if campaign_ok and st and witness_ok:
                st=witness_st or st
                origin=final=st["current_key"]
                events.append(run_and_slice("showmoney",.7))
                save_ok,sd=save_now();events.append(sd)
                phase_ok=bool(origin and save_ok)
        else:
            raise RuntimeError("unknown phase "+phase)
finally:
    if server.isalive():
        try:send("exit",1.0)
        except Exception:pass
    time.sleep(1);stop=True
    try:
        if server.isalive():server.terminate(force=True)
    except Exception:pass

text=snap();out.with_suffix(".server.txt").write_text(text,encoding="utf-8",errors="replace")
lines=clean(text).splitlines()
hard=[x for x in lines if re.search(
    r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",
    x,re.I)]
harness=[x for x in lines if "[QYZ G6 Harness]" in x]
report={
 "phase":phase,"server_started":server_started,"campaign_ok":campaign_ok,"phase_ok":phase_ok,
 "expected_submarine":sub_name,"expected_path_token":path_token,
 "origin":origin,"selected":destination,"final":final,"save_ok":save_ok,
 "statuses":statuses[-140:],"harness_lines":harness[-180:],
 "events":[x[-5000:] for x in events],"hard_errors":hard[-300:],
 "headless_server_gate":True,
 "network_witness_required":True,
 "network_witness_bound":any("WITNESS_BOUND" in x for x in events)
}
matching_statuses=[s for s in statuses if isinstance(s,dict) and (not path_token or path_token.lower() in str(s.get("sub_path","")).lower())]
report["submarine_identity_matched"]=bool(matching_statuses) if path_token else True
report["submarine_identity_lines"]=[s.get("line","") for s in matching_statuses[-20:]]
report["pass"]=bool(server_started and campaign_ok and phase_ok and report["network_witness_bound"] and report["submarine_identity_matched"] and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in {"events","statuses","harness_lines"}},ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
