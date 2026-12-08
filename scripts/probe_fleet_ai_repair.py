#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "[LRSS] D-15歼星舰"
path_token=sys.argv[4] if len(sys.argv)>4 else "3116931023"
observe_seconds=int(sys.argv[5]) if len(sys.argv)>5 else 75
out.parent.mkdir(parents=True,exist_ok=True)

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(240,100))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def clean(s):return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I|re.S)
    while time.time()<end and p.isalive():
        if r.search(clean(snap()[start:])):return True
        time.sleep(.2)
    return bool(r.search(clean(snap()[start:])))
def send(cmd,delay=.7):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)
def lua_cmd(src,delay=.8):
    send("lua "+" ".join(x.strip() for x in src.splitlines() if x.strip()),delay)

setup_lua=r"""
qyzRepairTarget=nil;qyzRepairBot=nil;qyzRepairOrderOk=false;qyzRepairStart=nil;
for c in Character.CharacterList do if tostring(c.Name)=='QYZRepairBot' then qyzRepairBot=c end end
local best=nil;local bestscore=1e30;
if qyzRepairBot~=nil then
  for i in Item.RepairableItems do
    if i.Submarine==Submarine.MainSub and i.MaxCondition>0 then
      local mech=false;
      for rr in i.Repairables do
        for sk in rr.RequiredSkills do
          if string.lower(tostring(sk.Identifier))=='mechanical' then mech=true end
        end
      end
      if mech then
        local old=i.Condition;local damaged=math.min(old,i.MaxCondition*0.35);i.Condition=damaged;
        local ok=false;pcall(function() ok=AIObjectiveRepairItems.IsValidTarget(i,qyzRepairBot,false,false) end);
        if ok then
          local dx=i.WorldPosition.X-qyzRepairBot.WorldPosition.X;local dy=i.WorldPosition.Y-qyzRepairBot.WorldPosition.Y;
          local score=dx*dx+dy*dy;if i.CurrentHull==qyzRepairBot.CurrentHull then score=score*0.01 end;
          if score<bestscore then if best~=nil then best.Item.Condition=best.Old end;best={Item=i,Old=old,Damaged=damaged};bestscore=score else i.Condition=old end
        else i.Condition=old end
      end
    end
  end
end
if best~=nil then
  qyzRepairTarget=best.Item;qyzRepairStart=best.Damaged;
  local ok,err=pcall(function()
    local op=OrderPrefab.Prefabs['repairsystems'];
    local ord=op.CreateInstance(OrderPrefab.OrderTargetType.Entity);
    qyzRepairBot.SetOrder(ord,true,false,true);
  end);
  qyzRepairOrderOk=ok;
  print('QYZ_REPAIR_SETUP|'..tostring(qyzRepairBot.Name)..'|'..tostring(qyzRepairTarget.ID)..'|'..tostring(qyzRepairTarget.Prefab.Identifier)..'|'..tostring(best.Old)..'|'..tostring(best.Damaged)..'|'..tostring(qyzRepairOrderOk)..'|'..tostring(err or '')..'|END');
else
  print('QYZ_REPAIR_SETUP|NO_TARGET|END');
end
"""
sample_lua=r"""
if qyzRepairTarget~=nil then
 print('QYZ_REPAIR_SAMPLE|'..tostring(qyzRepairTarget.ID)..'|'..tostring(qyzRepairTarget.Condition)..'|'..tostring(qyzRepairTarget.MaxCondition)..'|'..tostring(qyzRepairBot and qyzRepairBot.Name or 'nil')..'|END')
else print('QYZ_REPAIR_SAMPLE|NO_TARGET|END') end
"""

server_started=wait_for(r"Server started",70);campaign_started=False;round_started=False
if server_started:
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.2)
    send("gamemode campaign",.8)
    if wait_for(r"Do you want to start a new campaign",12):
        send("y",.4)
        if wait_for(r"Enter a save name",12):
            send("qyz-ai-repair",1.0)
            campaign_started=wait_for(r"Campaign started!",90)
            round_started=wait_for(r"Round started\.",120)
            if round_started:
                send("spawn mechanic inside 1 true QYZRepairBot",1.8)
                time.sleep(2)
                st=len(snap());lua_cmd(setup_lua,1.0);wait_for(r"QYZ_REPAIR_SETUP\|.*?\|END",30,st)
                for delay in [10,15,20,max(1,observe_seconds-45)]:
                    time.sleep(delay)
                    lua_cmd(sample_lua,.6)
    send("exit",1.0)

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass

raw=snap();out.with_suffix(".txt").write_text(raw,encoding="utf-8",errors="replace")
lines=clean(raw).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
setup=[x for x in lines if "QYZ_REPAIR_SETUP|" in x and "|END" in x]
samples=[]
for line in lines:
    m=re.search(r"QYZ_REPAIR_SAMPLE\|(\d+)\|([0-9.eE+-]+)\|([0-9.eE+-]+)\|(.*?)\|END",line)
    if m:samples.append({"id":int(m.group(1)),"condition":float(m.group(2)),"max":float(m.group(3)),"bot":m.group(4).strip()})
sm=None
if setup:
    sm=re.search(r"QYZ_REPAIR_SETUP\|(.*?)\|(\d+)\|(.*?)\|([0-9.eE+-]+)\|([0-9.eE+-]+)\|(true|false)\|(.*?)\|END",setup[-1],re.I)
start=float(sm.group(5)) if sm else None
final=samples[-1]["condition"] if samples else None
growth=(final-start) if start is not None and final is not None else None
report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "submarine":sub_name,"path_token":path_token,"transport":"external LuaCs console; no injected C# diagnostic package",
 "setup_line":setup[-1] if setup else None,
 "bot":sm.group(1).strip() if sm else None,"target_id":int(sm.group(2)) if sm else None,
 "target_prefab":sm.group(3).strip() if sm else None,"original_condition":float(sm.group(4)) if sm else None,
 "damaged_condition":start,"order_ok":(sm.group(6).lower()=="true") if sm else False,
 "samples":samples,"final_condition":final,"condition_growth":growth,"hard_errors":hard[-200:]
}
report["pass"]=bool(server_started and campaign_started and round_started and sm and report["order_ok"] and
                    len(samples)>=2 and growth is not None and growth>=5.0 and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
