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
    rec={"file":str(p),"markers":["HOSTILE_AE_BIND","HOSTILE_AE_PHASE","HOSTILE_AE_NAV","HOSTILE_AE_FORCEBIND"],"test_only_forcebind":True}
    rp.write_text(json.dumps(rec,indent=2),encoding="utf-8")
    print(rp.read_text())

if __name__=="__main__":
    main()
