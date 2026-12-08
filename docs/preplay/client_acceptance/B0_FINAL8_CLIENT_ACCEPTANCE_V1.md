# B0 final-8 Windows ClientGate acceptance kit — 2026-12-09

This kit is for the **only eight mandatory graphical ClientGate rows still open in canonical B0** after server G3/G6/G7/G8, drift, dependency and static compatibility closure.

It does not change the Steam collection, subscriptions, load order or `config_player.xml`. One real Windows session may close all eight, but each gate needs its own explicit observation; “the client launched” is never sufficient.

## Exact baseline

- Barotrauma: **1.15.34.1**
- private collection: **3852311895**
- canonical B0: **23 subscribed / 21 enabled**
- exact profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- all 15 expected active public Workshop IDs and all six canonical private-support package names must be present before Begin.

## One-session order

1. Run `scripts/b0_final8_client_acceptance.ps1 -Action Begin` while Barotrauma is closed. It fail-closes if the local active profile is not exact B0 and writes an observation template.
2. Start the ordinary Windows client with the unmodified exact B0 profile.
3. Exercise LuaCs Settings CN, Advanced AI + Kubek CN, D-15, Bastion, ADV Beacon CN, New Wrecks CN and T.S.M CN using the explicit assertions in `B0_FINAL8_CLIENT_ACCEPTANCE_V1.json`.
4. Deliberately scoped setup commands are allowed only to make the target content observable; they do not substitute for the graphical observation. Current 1.15.34.1 official console supports `forcebeaconstation/forcebeacon`, `forcewreck`, `unlockmission` and `spawnsub`.
5. Save/reload once, then fully exit the client. Put PASS/FAIL/NOT_RUN plus evidence notes in the generated observation JSON.
6. Run `-Action Finalize`. It collects only logs created/changed after Begin, rejects material errors, rechecks the exact 21-package identity, and emits a fail-closed `RESULT.json`.
7. Only gates explicitly PASS in that result may be migrated to `GLOBAL_MOD_REGISTRY.csv`.

## Boundary

D-15/Bastion require actual graphical vessel use; server round-start/G6 evidence does not replace it. Advanced AI requires a visible real bot behavior and current 3.5.6 GUI/localization. The five private supports require their own visible client output, not merely static 309/309 or server loading.

The existing accepted ClientGate results for BetterFabricatorUI, BetterHealthUI, QuickInventoryKeys, Enhanced Loading, item-attributes and LuaCs root are historical baselines and are not re-proven here.
