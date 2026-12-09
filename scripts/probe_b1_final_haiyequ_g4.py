#!/usr/bin/env python3
import json,os,pathlib,re,subprocess,sys,threading,time,xml.etree.ElementTree as ET
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3] if len(sys.argv)>3 else "[LRSS] D-15歼星舰"
path_token=sys.argv[4] if len(sys.argv)>4 else "3116931023"
observe_seconds=int(sys.argv[5]) if len(sys.argv)>5 else 75
out.parent.mkdir(parents=True,exist_ok=True)
save_name="qyz-ai-repair-"+re.sub(r"[^A-Za-z0-9_.-]+","-",path_token).strip("-")
settings_path=root/"serversettings.xml"
selected_setting={"path":str(settings_path),"expected_submarine":sub_name,"match":False}
try:
    tree=ET.parse(settings_path)
    tree.getroot().set("SelectedSubmarine",sub_name)
    tree.write(settings_path,encoding="utf-8",xml_declaration=True)
    actual=ET.parse(settings_path).getroot().attrib.get("SelectedSubmarine","")
    selected_setting["actual_submarine"]=actual
    selected_setting["match"]=(actual==sub_name)
except Exception as e:
    selected_setting["error"]=repr(e)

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
local mech=nil;local eng=nil;local charcount=0;
for c in Character.CharacterList do
  charcount=charcount+1;
  if tostring(c.Name)=='QYZRepairMech' then mech=c end
  if tostring(c.Name)=='QYZRepairEng' then eng=c end
end
local best=nil;local bestscore=1e30;local repairables=0;local mechitems=0;local elecitems=0;local validitems=0;
for i in Item.RepairableItems do
  if i.Submarine==Submarine.MainSub and i.MaxCondition>0 then
    repairables=repairables+1;
    local needmech=false;local needelec=false;
    for rr in i.Repairables do
      for sk in rr.RequiredSkills do
        local sid=string.lower(tostring(sk.Identifier));
        if sid=='mechanical' then needmech=true end
        if sid=='electrical' then needelec=true end
      end
    end
    if needmech then mechitems=mechitems+1 end;if needelec then elecitems=elecitems+1 end;
    local bot=nil;if needmech and mech~=nil then bot=mech elseif needelec and eng~=nil then bot=eng elseif mech~=nil then bot=mech elseif eng~=nil then bot=eng end
    if bot~=nil then
      local old=i.Condition;local damaged=math.min(old,i.MaxCondition*0.35);i.Condition=damaged;
      local ok=false;pcall(function() ok=AIObjectiveRepairItems.IsValidTarget(i,bot,false,false) end);
      if ok then
        validitems=validitems+1;
        local dx=i.WorldPosition.X-bot.WorldPosition.X;local dy=i.WorldPosition.Y-bot.WorldPosition.Y;
        local score=dx*dx+dy*dy;if i.CurrentHull==bot.CurrentHull then score=score*0.01 end;
        if score<bestscore then
          if best~=nil then best.Item.Condition=best.Old end;
          best={Item=i,Old=old,Damaged=damaged,Bot=bot};bestscore=score
        else i.Condition=old end
      else i.Condition=old end
    end
  end
end
print('QYZ_REPAIR_DIAG|chars='..tostring(charcount)..'|mechbot='..tostring(mech~=nil)..'|engbot='..tostring(eng~=nil)..'|repairables='..tostring(repairables)..'|mechitems='..tostring(mechitems)..'|elecitems='..tostring(elecitems)..'|valid='..tostring(validitems)..'|END');
if best~=nil then
  qyzRepairTarget=best.Item;qyzRepairStart=best.Damaged;qyzRepairBot=best.Bot;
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
 local bh='nil';local th='nil';local sel='nil';local obj='nil';local inv='';local dx=0;local dy=0;
 pcall(function() if qyzRepairBot.CurrentHull~=nil then bh=tostring(qyzRepairBot.CurrentHull.ID) end end);
 pcall(function() if qyzRepairTarget.CurrentHull~=nil then th=tostring(qyzRepairTarget.CurrentHull.ID) end end);
 pcall(function() if qyzRepairBot.SelectedItem~=nil then sel=tostring(qyzRepairBot.SelectedItem.Prefab.Identifier) end end);
 pcall(function() if qyzRepairBot.AIController~=nil and qyzRepairBot.AIController.ObjectiveManager~=nil and qyzRepairBot.AIController.ObjectiveManager.CurrentObjective~=nil then obj=tostring(qyzRepairBot.AIController.ObjectiveManager.CurrentObjective.Identifier) end end);
 pcall(function() for it in qyzRepairBot.Inventory.AllItems do local id=string.lower(tostring(it.Prefab.Identifier)); if string.find(id,'wrench',1,true) or string.find(id,'screwdriver',1,true) then inv=inv..id..',' end end end);
 pcall(function() dx=qyzRepairTarget.WorldPosition.X-qyzRepairBot.WorldPosition.X;dy=qyzRepairTarget.WorldPosition.Y-qyzRepairBot.WorldPosition.Y end);
 print('QYZ_REPAIR_SAMPLE|'..tostring(qyzRepairTarget.ID)..'|'..tostring(qyzRepairTarget.Condition)..'|'..tostring(qyzRepairTarget.MaxCondition)..'|'..tostring(qyzRepairBot and qyzRepairBot.Name or 'nil')..'|bh='..bh..'|th='..th..'|sel='..sel..'|obj='..obj..'|tools='..inv..'|dx='..tostring(dx)..'|dy='..tostring(dy)..'|END')
else print('QYZ_REPAIR_SAMPLE|NO_TARGET|END') end
"""

server_started=wait_for(r"Server started",70);campaign_started=False;round_started=False
if server_started:
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.2)
    send("gamemode campaign",.8)
    if wait_for(r"Do you want to start a new campaign",12):
        send("y",.4)
        if wait_for(r"Enter a save name",12):
            send(save_name,1.0)
            campaign_started=wait_for(r"Campaign started!",90)
            round_started=wait_for(r"Round started\.",120)
            if round_started:
                linked_lua=r"""
local main=Submarine.MainSub; local n=0; local pos={}; local distinct=0;
if main~=nil then
  pcall(function() main.RefreshConnectedSubs() end);
  for sub in main.GetConnectedSubs() do
    if sub~=main then
      local typ='';pcall(function() typ=string.lower(tostring(sub.Info.Type)) end);
      if typ~='outpost' and typ~='outpostmodule' then
        n=n+1;
        local x=0;local y=0;pcall(function() x=sub.WorldPosition.X-main.WorldPosition.X;y=sub.WorldPosition.Y-main.WorldPosition.Y end);
        local k=string.format('%.1f,%.1f',x,y);
        if pos[k]==nil then pos[k]=true;distinct=distinct+1 end
      end
    end
  end
end
print('QYZ_HAIYEQU_LINKED|connected='..tostring(n)..'|distinct='..tostring(distinct)..'|END')
"""
                linkmark=len(snap());lua_cmd(linked_lua,.8);wait_for(r"QYZ_HAIYEQU_LINKED\|.*?\|END",30,linkmark)
                send("enablecheats",.8)
                send("spawn mechanic inside 1 true QYZRepairMech",1.5)
                send("spawn engineer inside 1 true QYZRepairEng",1.5)
                time.sleep(4)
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
save_identity={"checked":False,"match":False,"expected_submarine":sub_name,"save_name":save_name}
localappdata=os.environ.get("LOCALAPPDATA")
if localappdata:
    try:
        save_dir=pathlib.Path(localappdata)/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
        saves=sorted(save_dir.glob(save_name+"*.save"),key=lambda p:p.stat().st_mtime,reverse=True)
        if saves:
            inspect_out=out.with_name(out.stem+"_SAVE_INSPECT.json")
            inspector=pathlib.Path(__file__).with_name("inspect_barotrauma_save.py")
            cp=subprocess.run([sys.executable,str(inspector),str(saves[0]),"--out",str(inspect_out)],
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")
            inspected=json.loads(inspect_out.read_text(encoding="utf-8")) if cp.returncode==0 and inspect_out.exists() else {}
            actual=inspected.get("submarine","")
            save_identity.update({"checked":True,"match":actual==sub_name,"actual_submarine":actual,
                                  "save":str(saves[0]),"inspect_rc":cp.returncode})
        else:
            save_identity["reason"]="save_not_found"
    except Exception as e:
        save_identity["reason"]=repr(e)
else:
    save_identity["reason"]="LOCALAPPDATA_unset"
lines=clean(raw).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
diag=[x for x in lines if "QYZ_REPAIR_DIAG|" in x and "|END" in x]
setup=[x for x in lines if "QYZ_REPAIR_SETUP|" in x and "|END" in x]
linked=[x for x in lines if "QYZ_HAIYEQU_LINKED|" in x and "|END" in x]
linked_match=re.search(r"QYZ_HAIYEQU_LINKED\|connected=(\d+)\|distinct=(\d+)\|END",linked[-1]) if linked else None
samples=[]
for line in lines:
    m=re.search(r"QYZ_REPAIR_SAMPLE\|(\d+)\|([0-9.eE+-]+)\|([0-9.eE+-]+)\|([^|]*)(.*?)\|END",line)
    if m:
        extra={}
        for k,v in re.findall(r"\|([^=|]+)=([^|]*)",m.group(5)):
            extra[k]=v
        samples.append({"id":int(m.group(1)),"condition":float(m.group(2)),"max":float(m.group(3)),"bot":m.group(4).strip(),**extra})
sm=None
if setup:
    sm=re.search(r"QYZ_REPAIR_SETUP\|(.*?)\|(\d+)\|(.*?)\|([0-9.eE+-]+)\|([0-9.eE+-]+)\|(true|false)\|(.*?)\|END",setup[-1],re.I)
start=float(sm.group(5)) if sm else None
final=samples[-1]["condition"] if samples else None
growth=(final-start) if start is not None and final is not None else None
report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "submarine":sub_name,"path_token":path_token,"save_name":save_name,
 "selected_setting":selected_setting,"save_identity":save_identity,
 "transport":"external LuaCs console; no injected C# diagnostic package",
 "diag_line":diag[-1] if diag else None,"setup_line":setup[-1] if setup else None,
 "linked_line":linked[-1] if linked else None,
 "connected_linked_craft":int(linked_match.group(1)) if linked_match else None,
 "distinct_linked_positions":int(linked_match.group(2)) if linked_match else None,
 "bot":sm.group(1).strip() if sm else None,"target_id":int(sm.group(2)) if sm else None,
 "target_prefab":sm.group(3).strip() if sm else None,"original_condition":float(sm.group(4)) if sm else None,
 "damaged_condition":start,"order_ok":(sm.group(6).lower()=="true") if sm else False,
 "samples":samples,"final_condition":final,"condition_growth":growth,"hard_errors":hard[-200:]
}
report["pass"]=bool(server_started and campaign_started and round_started and selected_setting.get("match") and
                    save_identity.get("match") and linked_match and
                    report["connected_linked_craft"]>=8 and report["distinct_linked_positions"]>=8 and
                    sm and report["order_ok"] and len(samples)>=2 and
                    growth is not None and growth>=5.0 and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
