# LuaCsForBarotrauma 1.0.122 root ClientGate closure — 2026-12-09

This closes the **root infrastructure package's Windows client compatibility** from preserved exact-payload evidence. It does not close the separate QYZ policy-option localization GUI gate.

## Exact payload identity

Historical accepted Windows Workshop snapshot:
- Workshop: **2559634234 — LuaCsForBarotrauma**
- modversion: **1.0.122**
- declared gameversion: **1.15.34.1**
- filelist SHA-256: `c810ed17fc650cdab2cc169c52ab11933bdddc5f041d16ddd7608fa8d1fabee2`
- behavior SHA-256: `2fb5ab1b0c4f79c575511acd1e9039cdeb322e8f5bf6a9bf30bf3ff9def46536`

Current B0 `B0-public-payload-lock.json` pins the same Workshop ID to version **1.0.122** and the same filelist SHA-256 `c810ed17...ee2`.

## Preserved Windows client profile

`NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.json` is a real Barotrauma **1.15.34.1 Windows client** / Simplified-Chinese acceptance on the profile whose Windows snapshot explicitly contains 2559634234. It records:

- 15/15 Workshop items present;
- main menu / new campaign / generation / playable round / movement PASS;
- autosave PASS;
- full profile restart PASS;
- save list/load and post-reload movement PASS;
- Chinese visual smoke PASS;
- material runtime errors: **0**.

Because the accepted profile and current B0 lock bind the exact same LuaCs payload, the root's client package compatibility does not need to be re-run.

## Boundary

For Workshop 2559634234:
- `ClientGate: PENDING -> PASS_PROFILE`.

Still open and explicitly **not** implied by this closure:
- G6 station transition;
- feature-specific client/network semantics beyond the accepted profile;
- graphical Simplified-Chinese visibility for the separate `QYZ LuaCs Policy Options CN 1.0.122` support (Disabled / Prompt / Enabled);
- future Workshop drift.
