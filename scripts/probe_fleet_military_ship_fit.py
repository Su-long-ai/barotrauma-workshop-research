#!/usr/bin/env python3
"""Runtime fleet/military fit probe without injecting C# test assemblies.

The probe uses the existing LuaCs debug-console bridge only after a real
campaign round starts, so C#-bearing vessels such as Red Morning are tested
without InternalsAwareAssembly collisions from diagnostic packages.
"""
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
sub_name=sys.argv[3];assert_token=sys.argv[4]
out.parent.mkdir(parents=True,exist_ok=True)

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(230,95))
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
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I|re.S)
    while time.time()<end and p.isalive():
        if r.search(clean(snap()[start:])):return True
        time.sleep(.25)
    return bool(r.search(clean(snap()[start:])))
def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)

# Package-key mapping mirrors the reusable G3 C# audit, but executes in Lua so
# no diagnostic C# assembly enters the tested content graph.
lua = r'''
local function tags(p)
  local s=''
  for t in p.Tags do s=s..','..string.lower(tostring(t)) end
  return s
end
local function pkgkey(p)
  local n=string.lower(tostring(p.ContentPackage and p.ContentPackage.Name or ''))
  if string.find(n,'enhanced armaments') then return 'EA' end
  if string.find(n,'s.a.f.s') then return 'SAFS' end
  if string.find(n,'advancedarmor') then return 'AA' end
  if string.find(n,'ssparky') then return 'GUNNERY' end
  if string.find(n,'ammo storage') or string.find(n,'switchable ammo storage') then return 'AMMOSTORAGE' end
  return ''
end
local function weaponcontainer(i)
  local id=string.lower(tostring(i.Prefab.Identifier))
  local tg=tags(i.Prefab)
  return string.find(id,'loader') or string.find(id,'rack') or string.find(id,'ammo') or
         string.find(tg,'turretammosource') or string.find(tg,'ammosource') or
         string.find(tg,'ammoboxcontainer') or string.find(tg,'coilgun') or
         string.find(tg,'railgun') or string.find(tg,'chaingun') or
         string.find(tg,'flak') or string.find(tg,'pulselaser') or string.find(tg,'depthcharge')
end
local function shipammo(p)
  local id=string.lower(tostring(p.Identifier)); local tg=tags(p)
  local a=string.find(tg,'ammo') or string.find(id,'ammo') or string.find(id,'shell') or
          string.find(id,'round') or string.find(id,'magazine') or string.find(id,'mag')
  local s=string.find(tg,'turret') or string.find(tg,'coilgun') or string.find(tg,'railgun') or
          string.find(tg,'chaingun') or string.find(tg,'flak') or string.find(tg,'pulselaser') or
          string.find(tg,'depthcharge') or string.find(id,'ammobox') or string.find(id,'coilgun') or
          string.find(id,'railgun') or string.find(id,'chaingun') or string.find(id,'flak') or
          string.find(id,'pulselaser') or string.find(id,'depthcharge')
  return a and s
end
local s=Submarine.MainSub
local items=0;local containers=0;local wc={};local wcitems={}
for i in Item.ItemList do
  if i.Submarine==s then
    items=items+1
    local c=i.GetComponentString('ItemContainer')
    if c~=nil then
      containers=containers+1
      if weaponcontainer(i) then table.insert(wc,c);table.insert(wcitems,i) end
    end
  end
end
local ammo=0;local compatible=0
local pk={EA={0,0},SAFS={0,0},AA={0,0},GUNNERY={0,0},AMMOSTORAGE={0,0}};local gunammo={}
for q in ItemPrefab.Prefabs do
  if shipammo(q) then
    ammo=ammo+1
    local ok=false
    for _,c in ipairs(wc) do
      local good,yes=pcall(function() return c.CanBeContained(q) end)
      if good and yes then ok=true;break end
    end
    if ok then compatible=compatible+1 end
    local k=pkgkey(q)
    if k~='' then
      pk[k][1]=pk[k][1]+1
      if ok then pk[k][2]=pk[k][2]+1 end
      if k=='GUNNERY' then table.insert(gunammo,{q,ok}) end
    end
  end
end
print('QYZ_SHIPFIT|'..tostring(s.Info.Name)..'|'..tostring(s.Info.FilePath)..'|'..
      tostring(items)..'|'..tostring(containers)..'|'..tostring(#wc)..'|'..
      tostring(ammo)..'|'..tostring(compatible)..'|END')
for k,v in pairs(pk) do
  if v[1]>0 then print('QYZ_FITPKG|'..k..'|'..tostring(v[1])..'|'..tostring(v[2])..'|END') end
end
if pk.GUNNERY[1]>0 and pk.GUNNERY[2]==0 then
  local n=0
  for _,i in ipairs(wcitems) do
    n=n+1;if n>64 then break end
    print('QYZ_WC|'..tostring(i.Prefab.Identifier)..'|'..tags(i.Prefab)..'|'..
          tostring(i.Prefab.ContentPackage and i.Prefab.ContentPackage.Name or '')..'|END')
  end
  n=0
  for _,v in ipairs(gunammo) do
    n=n+1;if n>64 then break end
    local q=v[1]
    print('QYZ_GUNAMMO|'..tostring(q.Identifier)..'|'..tags(q)..'|'..
          tostring(q.ContentPackage and q.ContentPackage.Name or '')..'|'..tostring(v[2])..'|END')
  end
end
'''

server_started=wait_for(r"Server started",70);campaign_started=False;round_started=False
if server_started:
    send('sub "'+sub_name.replace('"','\\\"')+'"',1.3)
    send("gamemode campaign",1.0)
    if wait_for(r"Do you want to start a new campaign",12):
        send("y",.5)
        if wait_for(r"Enter a save name",12):
            send("qyz-ship-fit",1.2)
            campaign_started=wait_for(r"Campaign started!",90)
            round_started=wait_for(r"Round started\.",120)
            if round_started:
                st=len(snap())
                # LuaCs debug console accepts a single command line; collapse
                # whitespace only outside string literals used by this probe.
                cmd="lua "+" ".join(x.strip() for x in lua.splitlines() if x.strip())
                send(cmd,1.5)
                wait_for(r"QYZ_SHIPFIT\|.*?\|END",45,st)
    send("exit",1.0)

time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass

text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
lines=clean(text).splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
ship=[x for x in lines if "QYZ_SHIPFIT|" in x and "|END" in x]
packages={};weapon_container_samples=[];gunnery_ammo_samples=[]
for line in lines:
    m=re.search(r"QYZ_FITPKG\|(\S+)\|(\d+)\|(\d+)\|END",line)
    if m:packages[m.group(1)]={"ship_ammo":int(m.group(2)),"compatible":int(m.group(3))}
    m=re.search(r"QYZ_WC\|([^|]*)\|([^|]*)\|([^|]*)\|END",line)
    if m:weapon_container_samples.append({"identifier":m.group(1),"tags":m.group(2),"package":m.group(3)})
    m=re.search(r"QYZ_GUNAMMO\|([^|]*)\|([^|]*)\|([^|]*)\|(true|false)\|END",line,re.I)
    if m:gunnery_ammo_samples.append({"identifier":m.group(1),"tags":m.group(2),"package":m.group(3),"compatible":m.group(4).lower()=="true"})
sm=None
if ship:
    sm=re.search(r"QYZ_SHIPFIT\|(.*?)\|(.*?)\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|END",ship[-1])
report={
 "server_started":server_started,"campaign_started":campaign_started,"round_started":round_started,
 "probe_transport":"external LuaCs console; no diagnostic C# content package",
 "shipfit_line":ship[-1] if ship else None,
 "sub":sm.group(1).strip() if sm else None,"path":sm.group(2).strip() if sm else None,
 "items":int(sm.group(3)) if sm else None,"containers":int(sm.group(4)) if sm else None,
 "weapon_containers":int(sm.group(5)) if sm else None,"ship_ammo":int(sm.group(6)) if sm else None,
 "compatible_ship_ammo":int(sm.group(7)) if sm else None,
 "package_fit":packages,"weapon_container_samples":weapon_container_samples,
 "gunnery_ammo_samples":gunnery_ammo_samples,"hard_errors":hard[-200:]
}
path_norm=(report["path"] or "").replace("\\","/").lower()
report["path_assert_matched"]=assert_token.lower() in path_norm
report["pass"]=bool(server_started and campaign_started and round_started and report["path_assert_matched"] and
                    report["weapon_containers"] and report["weapon_containers"]>0 and
                    report["ship_ammo"] and report["ship_ammo"]>0 and
                    report["compatible_ship_ammo"] and report["compatible_ship_ammo"]>0 and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
