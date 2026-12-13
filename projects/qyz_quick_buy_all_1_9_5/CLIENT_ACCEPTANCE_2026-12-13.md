# QYZ Quick Buy All 1.9.5 — Real Windows Client Acceptance

Date: 2026-12-13
Game: Barotrauma 1.15.38.1
Workshop item under test: 3854340017
Environment: user's real Windows client and current enabled mod configuration.
Real campaign save was never modified; every transactional test used a disposable copy named `QYZ_B1_CLIENT_ACCEPTANCE.save`.

## Production fix validated

The production inventory and capability logic now derives the real campaign crew from `GameMain.GameSession.CrewManager.GetCharacters()` instead of scanning all `Character.CharacterList` Team1 characters.

The old Team1 approach counted 24 characters at the outpost even though the campaign crew was only 8. Sixteen friendly outpost NPCs could therefore contaminate both carried-inventory counts and crew-scaled durable demand.

The fix is applied to:
- portable crew inventory accounting;
- crew-count inputs for restock/capability demand;
- durable planning paths;
- craft recommendation user selection.

## v2 -> v3 learning-state migration

The real pre-migration state contained the live pollution observed on 2026-12-12.

Observed migration result:
- state version: 2 -> 3;
- polluted learned records cleared: 33;
- records with genuine observed consumption preserved: 160;
- bluewire learned target: 310 -> 0;
- waterdetector learned target: 83 -> 0;
- textdisplay learned target: 63 -> 0;
- steel learned target remained 32;
- smgmagazine learned target remained 16.

Utility/building components no longer participate in adaptive consumption learning. Materials, medical supplies, ammunition and other genuine consumables retain adaptive learning.

## Current local trade coverage

Static scan after the migration/classifier hardening:
- enabled packages: 84;
- trade-price prefabs: 1472;
- potentially store-sold prefabs: 939;
- classification errors: 0;
- protected blueprints/story/poison/decorative content remains HOLD.

## Disposable real-client transaction acceptance

The acceptance harness uses the exact production restock command and production logistics-stock accounting.

Test sequence:
1. load a disposable copy of the current real campaign save;
2. wait for inventory, crew, pending cargo and store state to stabilize;
3. run preview and require no mutation;
4. execute the first real station restock;
5. execute an immediate second restock and require zero duplicate purchase;
6. serialize the live runtime submarine exactly like the native successful single-player transition path:
   `GameSession.SubmarineInfo = new SubmarineInfo(GameSession.Submarine)`;
7. save and reload;
8. execute another restock and require zero new shortage purchase;
9. serialize/save/reload a second time;
10. execute another restock and require zero new shortage purchase;
11. verify originally purchased items survived both reloads and balance never increased during buying.

Final result: **PASS**

- real crew count: 8 -> 8 -> 8;
- first purchase pending delta: 28;
- immediate duplicate delta: 0;
- first reload duplicate delta: 0;
- second reload duplicate delta: 0;
- purchased-item persistence: PASS;
- balance direction: PASS;
- no utility/building junk appeared in the purchase set.

First purchase identifiers:
- advancedarmor_exosuit_compositeplate
- advancedarmor_exosuit_emfieldgenerator
- bodyarmor
- opium
- oxygentank
- pomegrenadeextract
- railgunharpoon
- scp_armykit
- scp_painkillers
- scp_smallcivkit

Tracked durable/oxygen inventory across native reloads:
- divingsuit: 9 -> 9 -> 9;
- oxygentank: 18 -> 20 -> 20;
- advancedarmor_night_vision_goggles: 2 -> 2 -> 2.

## Important harness correction

Earlier disposable tests falsely suggested that delivered cargo disappeared after reload. The old harness called `SaveUtil.SaveGame` directly after cargo delivery.

Barotrauma's normal single-player save transition first snapshots the live submarine:
`GameMain.GameSession.SubmarineInfo = new SubmarineInfo(GameMain.GameSession.Submarine)`
and only then calls `SaveUtil.SaveGame`.

Without that snapshot step, newly delivered runtime cargo is intentionally absent from the stale `SubmarineInfo`, creating a false persistence failure. The final PASS above uses the native save order and performs two complete save/reload cycles.

## Local formal Runtime after acceptance

Assembly version: 1.9.5.0
SHA-256: 73E70E03E659E1299D72ACA96AD6AC1DCC97C929DC59DAED54519CCCD7F5E522

The acceptance DLL, disposable save, temporary state and temporary approval entries were removed after the test. The formal Runtime and pre-test production learning state were restored, and no Barotrauma client process remained running.
