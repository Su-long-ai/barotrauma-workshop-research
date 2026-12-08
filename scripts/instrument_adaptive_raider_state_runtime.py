#!/usr/bin/env python3
"""Inject narrow test-only markers into Adaptive Europa Raider state/steering.

The patch is fail-closed and is applied only to a temporary Workshop copy.
It proves whether Adaptive binds the Raider submarine and reaches its own
navigation loop independently of Enhanced Pirates' EnemyScaling hooks.
"""
from __future__ import annotations
import argparse, json, pathlib

def replace_once(text: str, old: str, new: str, label: str) -> str:
    n=text.count(old)
    if n != 1:
        raise RuntimeError(f"{label}: expected exactly 1 anchor, found {n}")
    return text.replace(old,new,1)

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--report",required=True)
    a=ap.parse_args()
    p=pathlib.Path(a.root)/"Lua/ae_raiders.lua"
    s=p.read_text(encoding="utf-8")

    bind='st.sub=s; st.mission=mine; st.home=s.WorldPosition; st.started=now()'
    s=replace_once(
        s, bind,
        bind+'\n    print("[HOSTILE_AE_BIND] sub="..tostring(st.sub and st.sub.Info and st.sub.Info.Name or "-").." phase="..tostring(st.phase))',
        "bind"
    )

    phase='setPhase("lurk","round start")'
    s=replace_once(
        s, phase,
        phase+'\n    print("[HOSTILE_AE_PHASE] sub="..tostring(st.sub and st.sub.Info and st.sub.Info.Name or "-").." phase="..tostring(st.phase))',
        "round-start phase"
    )

    own='if own~=st.sub then return end'
    s=replace_once(
        s, own,
        own+'\n    if not __hostileAeNavLogged then __hostileAeNavLogged=true; print("[HOSTILE_AE_NAV] sub="..tostring(st.sub and st.sub.Info and st.sub.Info.Name or "-").." phase="..tostring(st.phase).." own=true") end',
        "navigation ownership"
    )

    s=replace_once(s,'-- ---------- 3. hooks ----------','-- ---------- 3. hooks ----------\nlocal __hostileAeActivationLogged=nil\nlocal __hostileAeNoMissionLogged=false\nlocal __hostileAeNoSubLogged=false','activation log state')

    activate=' local mine,other=ourMission()\n if not mine or other then return false end\n local s=findSub(mine)\n if not s then return false end'
    activate_new='local mine,other=ourMission()\n    local mission_id=idOf(mine)\n    local mission_sub="-"\n    pcall(function() mission_sub=tostring(mine and mine.EnemySubmarineInfo and mine.EnemySubmarineInfo.Name or "-") end)\n    if mine then\n        if __hostileAeActivationLogged~=mission_id then __hostileAeActivationLogged=mission_id; __hostileAeNoMissionLogged=false; print("[HOSTILE_AE_ACTIVATE] mission="..mission_id.." other="..tostring(other).." expected_sub="..mission_sub) end\n    elseif not __hostileAeNoMissionLogged then\n        __hostileAeNoMissionLogged=true; print("[HOSTILE_AE_ACTIVATE] mission=none other="..tostring(other))\n    end\n    if not mine or other then return false end\n    local s=findSub(mine)\n    if not s then if not __hostileAeNoSubLogged then __hostileAeNoSubLogged=true; print("[HOSTILE_AE_ACTIVATE] mission="..mission_id.." expected_sub="..mission_sub.." loaded_sub=none") end; return false end\n    __hostileAeNoSubLogged=false\n    print("[HOSTILE_AE_ACTIVATE] mission="..mission_id.." expected_sub="..mission_sub.." loaded_sub="..tostring(s.Info and s.Info.Name or "-").." type="..tostring(s.Info and s.Info.Type or "-"))'
    s=replace_once(s,activate,activate_new,"campaign mission activation")

    unlock=' if outpost and cfg.enabled then pcall(R.UnlockAround,false) end'
    unlock_new='if outpost and cfg.enabled then cfg.debug=true; local n,why=R.UnlockAround(true); print("[HOSTILE_AE_UNLOCK] count="..tostring(n).." reason="..tostring(why)) end'
    s=replace_once(s,unlock,unlock_new,"force unlock at test outpost")

    added=' local added=0\n local conns={}'
    added_new=' local added=0\n local __testDestination=nil\n local conns={}'
    s=replace_once(s,added,added_new,"capture unlocked destination")

    unlocked_legacy='if ok then added=added+1; log("unlocked "..id.." on the route to "..tostring(other.DisplayName)) else log("unlock failed: "..tostring(err)) end'
    unlocked_patched='''if ok and unlocked~=nil then
       added=added+1
       log("unlocked "..id.." on the route to "..tostring(other.DisplayName))
      elseif not ok then
       log("unlock failed: "..tostring(err))
      else
       log("unlock rejected by engine: "..id.." on the route to "..tostring(other.DisplayName))
      end'''
    if unlocked_patched in s:
        unlocked_new='''if ok and unlocked~=nil then
       added=added+1
       if __testDestination==nil then __testDestination=other end
       log("unlocked "..id.." on the route to "..tostring(other.DisplayName))
      elseif not ok then
       log("unlock failed: "..tostring(err))
      else
       log("unlock rejected by engine: "..id.." on the route to "..tostring(other.DisplayName))
      end'''
        s=replace_once(s,unlocked_patched,unlocked_new,"capture first Raider destination (production-patched)")
    else:
        unlocked_new='if ok then added=added+1; if __testDestination==nil then __testDestination=other end; log("unlocked "..id.." on the route to "..tostring(other.DisplayName)) else log("unlock failed: "..tostring(err)) end'
        s=replace_once(s,unlocked_legacy,unlocked_new,"capture first Raider destination (legacy)")

    sync=' if added>0 then syncMap(camp) end'
    sync_new=' if added>0 then syncMap(camp) end\n print("[HOSTILE_AE_UNLOCK] count="..tostring(added).." destination="..tostring(__testDestination and __testDestination.DisplayName or "-"))'
    # Do not select/load the next level from inside the roundStart hook. CampaignMode
    # is still initializing the outpost round here; doing so re-enters the hook and
    # causes recursive Lua callbacks and index errors. The workflow drives transition
    # after roundStart returns via campaigndestination + end + start.
    s=replace_once(s,sync,sync_new,"log unlocked route without in-hook transition")
    round=' reset(); st.scanUntil=now()+60\n local outpost=false; pcall(function() outpost=Level.IsLoadedOutpost==true end)'
    round_new='reset(); st.scanUntil=now()+60\n local outpost=false; pcall(function() outpost=Level.IsLoadedOutpost==true end)\n local camp=campaign()\n local location="-"; local routes=0\n pcall(function() if camp and camp.Map and camp.Map.CurrentLocation then location=tostring(camp.Map.CurrentLocation.DisplayName); for c in camp.Map.CurrentLocation.Connections do routes=routes+1 end end end)\n print("[HOSTILE_AE_ROUNDSTART] campaign="..tostring(camp~=nil).." outpost="..tostring(outpost).." location="..location.." routes="..tostring(routes))'
    s=replace_once(s,round,round_new,"campaign round-start context")
    # Test-only deterministic ownership injection. It does not alter the Workshop package on disk:
    # the focused workflow applies this only to /tmp/adaptive-patched. Bind the first actually
    # loaded EnemySubmarine/AIControlled submarine so the EP and Adaptive navigation patches see the SAME object.
    go='elseif a=="go" then if st.sub then st.started=-1e9; setPhase("approach","console") end'
    force='''elseif a=="forcebind" then
        local found=nil
        pcall(function()
            for i=0,Submarine.Loaded.Count-1 do
                local cand=Submarine.Loaded[i]
                local typ=(cand and cand.Info) and tostring(cand.Info.Type) or ""
                local enemyType = string.find(typ,"AIControlled",1,true)~=nil or string.find(typ,"EnemySubmarine",1,true)~=nil
                if cand~=nil and cand~=main() and enemyType then
                    found=cand
                    break
                end
            end
        end)
        if found~=nil then
            st.sub=found; st.mission=nil; st.home=found.WorldPosition; st.started=now()
            setPhase("lurk","test forcebind")
            print("[HOSTILE_AE_FORCEBIND] sub="..tostring(found.Info and found.Info.Name or "-").." type="..tostring(found.Info and found.Info.Type or "-"))
            return "forcebound "..tostring(found.Info and found.Info.Name or "-")
        end
        print("[HOSTILE_AE_FORCEBIND] failed=no EnemySubmarine/AIControlled submarine")
        return "forcebind failed"
    '''+go
    s=replace_once(s,go,force,"test-only forcebind command")

    p.write_text(s,encoding="utf-8")
    rp=pathlib.Path(a.report);rp.parent.mkdir(parents=True,exist_ok=True)
    rec={"file":str(p),"markers":["HOSTILE_AE_BIND","HOSTILE_AE_PHASE","HOSTILE_AE_NAV","HOSTILE_AE_FORCEBIND","HOSTILE_AE_ACTIVATE","HOSTILE_AE_ROUNDSTART","HOSTILE_AE_UNLOCK"],"test_only_forcebind":True}
    rp.write_text(json.dumps(rec,indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
