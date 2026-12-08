# Adaptive Europa Raider G4 — production protocol PASS — 2026-12-09

Actions run **48150438548**, job **147775802271** — **SUCCESS**.

This is the authoritative candidate G4 behavior proof for Adaptive Europa on Barotrauma 1.15.34.1. It supersedes the earlier red harness attempts that either selected a mission after ending the source outpost or never activated the selected Raider mission in the travel round.

## Production route

The harness used the same production campaign control boundary as the now-green G6 infrastructure:

1. fresh campaign source-outpost round;
2. Adaptive's real Raider unlock path exposes an authored route;
3. connected protocol client sends real **ManageCampaign** map/mission selection while still in the source outpost;
4. connected protocol client sends real **ManageRound** to leave the source outpost;
5. server enters the normal campaign travel transition;
6. the next real travel round contains the selected Adaptive Raider mission and its spawned submarine;
7. the Adaptive bind/navigation state machine is observed.

No console `end` is used between mission selection and the production ManageRound transition.

## Exact runtime receipts

Route:
- current location index: **108**
- destination index: **64**
- selected mission index: **0**
- mission: **ae_raiders_small**
- forced: **false**
- destination: **融水居住哨站**

Production protocol:
- `[fake-g6] select_map current=108 selected=64 mission=0 name=AdaptiveG4Bot01`
- `[fake-g6] manage_round_start name=AdaptiveG4Bot01`

Server state before/after transition:
- selected Raider mission observed: `ae_raiders_small ... ours=true`
- active travel mission observed: `ae_raiders_small type=Pirate ... ours=true`
- real Raider submarine loaded: **DugongPirate**, type 5
- production-selected Raider: **true**
- production-active Raider: **true**

Adaptive behavior:
- `[HOSTILE_AE_BIND] sub=DugongPirate phase=none`
- `[HOSTILE_AE_NAV] sub=DugongPirate phase=lurk own=true`

Round topology:
- source outpost round: `outpost=true`
- Raider travel round: `outpost=false`
- total observed rounds: **2**

Health:
- hard errors: **[]**
- command errors: **[]**
- final result: **pass=true**
- relationship: `CANDIDATE_G4_PRODUCTION_PROTOCOL`

## Gate meaning

Adaptive Europa G4 candidate behavior is now **PASS_PROFILE** for the isolated LuaCs + Adaptive production-protocol candidate:
- real authored Raider mission;
- real campaign selection;
- real travel activation;
- real Raider submarine;
- real Adaptive bind/navigation ownership.

This does not by itself claim the final cross-stack G8. Enhanced Pirates + Adaptive ownership/order and the strong fleet/military/world final profile still require their own exact combined gates.

The prior natural G3 proof (run **48106114820**, 5/6 naturally positive independent campaigns) remains separate and reusable.
