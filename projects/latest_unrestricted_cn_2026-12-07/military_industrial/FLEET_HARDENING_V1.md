# Expanded Military + Fleet Hardening V1

Status: 2026-12-08

## Package-level matrix

Expanded Military = MAIN + FFE + Tidebreaker + current local Chinese deltas.

Strict current 1.15.34.1 package startup has passed with:
- T.S.M / Guanwai route;
- Yamato + dependencies;
- Typhoon;
- King Immortal.

These startup passes prove package/API/load-order coexistence, not actual armament adoption.

## Static vessel integration

The final fleet audit shows:
- selected player vessels do not directly embed the new EA/FFE/Tide/Ssparky military identifiers as their built-in armament;
- many vessels expose vanilla loader/rack compatibility surfaces touched by Ssparky;
- Guanwai is the clearest retrofit surface because it exposes generic small/large turret hardpoints.

Therefore the military route and fleet route are compatible but mostly parallel: enabling stronger weapon packs does not automatically rebuild every submarine's installed weapons.

## Real round-start proof

Dedicated profile: Expanded Military + T.S.M Guanwai.

The first Windows harness was invalid because current DedicatedServer explicitly ignores redirected stdin. It produced no military/TSM material error, but it also did not actually send the sub/start commands.

The replacement Linux PTY harness reuses the already proven fleet technique and is valid.

Result:
- server started: PASS
- exact selected submarine: `【TSM】重型火力支援舰 '关外'`
- no Dugong fallback: PASS
- round signal: `Round started`
- hard material errors: 0
- overall: PASS

Evidence:
- `hardening/fleet_guanwai_round_v1/RESULT.json`
- `.github/workflows/military_fleet_guanwai_round_v1.yml`

## Decision

Expanded Military is technically safe with the highest-value Guanwai fleet candidate through a real round start.

Do not claim that Guanwai is already using every new military weapon. A future retrofit profile should only be added if it creates real gameplay value beyond the existing generic hardpoints and does not break the vessel author's wiring/ammo logistics.
