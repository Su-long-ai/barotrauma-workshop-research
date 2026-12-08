# Global Compat Handoff — New Wrecks V3

Route: world/exploration  
Root: **2184257427 New Wrecks**  
New default profile: **QYZ_WORLD_MAIN_V6.xml**

## Close the stale blocker

Global matrix currently carries:
`RUNTIME_WRECK_LABEL_ACCEPTANCE`.

That blocker is now closed.

Evidence:
- `cloud_wreck_generation_matrix/WRECK_MATRIX.json`: 8/8 real rounds; natural New Wrecks target; actual mapped label; positive QYZ CN patch hit.
- `cloud_new_wrecks_content_only/CONTENT_ONLY.json`: 4/4 real rounds **without M&S**, natural target + label + positive patch, zero dependency/severe errors.
- `cloud_new_wrecks_main_campaign/MAIN_V6_CAMPAIGN_GATE.json`: fresh campaign + real round + save + second-process reload, M&S absent, zero severe errors, pass.
- `cloud_new_wrecks_main_campaign/PTY_MAIN_V6_RELOAD.json`: campaign loaded, campaign status/current location present, support loaded, pass.

## Global composition change requested

Promote:
- 2184257427 New Wrecks
- local QYZ New Wrecks CN Runtime 1.0
- 2559634234 LuaCsForBarotrauma

to the world MAIN/default composition.

Do **not** auto-add:
- 2772926011 Movable and Sellable Wrecks.

M&S is now `OPTIONAL_SALVAGE`. It is not a New Wrecks hard dependency and current code/public evidence has a materially wider synchronization/state-mutation surface.

## Existing translation binding

Keep the current global binding:
`2184257427 -> QYZ New Wrecks CN Runtime 1.0`.

The original adversarial `.sub` text report remains provenance; the generated support + positive real-spawn runtime evidence is the newer authority for the confirmed visible literals.

## M&S optional gate

Only admit M&S to an opt-in salvage variant after:
- attachment;
- actual movement;
- client/server position agreement;
- docking/release;
- sale/reward;
- salvage mission state;
- save/level transition

are all accepted on the current client/server stack.
