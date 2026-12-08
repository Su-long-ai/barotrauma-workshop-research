# World candidate G7 lifecycle evidence — 2026-12-09

Authority: `docs/governance/SERVER_ACCEPTANCE_GATES.md` G7.  
Actions run: **48115928514** on `agent/world-exploration-ecosystem-20261208`.

This is candidate-level lifecycle/stability evidence only. Every profile explicitly reports
`campaign_location_transition = NOT_RUN`; therefore this document does **not** satisfy G6.

All three jobs used the same proven Windows Dedicated endurance engine:
- Barotrauma target 1.15.34.1;
- one fresh campaign followed by two exact same-save clean-process reloads;
- three real campaign rounds, minimum 85 s each;
- campaign heartbeats throughout;
- exact listed-save path/SHA match on both reloads;
- normal-exit save receipts;
- material errors = [];
- exact profile/load/config/server hashes recorded.

## Artifacts and Ruins Enhanced — PASS_PROFILE

Job **147653416532** — SUCCESS.

- profile: `QYZ_WORLD_G7_ARE_V1.xml`
- profile file SHA256: `396b62b397521c46f276a23d08097627b12c1269636e8273ecc20f880dc78b7f`
- profile semantic SHA256: `6976176598578064032906c85406296a6169b01c68cc90322b244892788ee85e`
- load plan SHA256: `784fe03637a6f74392b409872afa346608ef8764a4bdc22c31377d6d7b16f590`
- materialized config SHA256: `11555eb07080b53d92e73854983833e95d1b201a18db3d9fdc23e258de63ae22`
- server exe SHA256: `0c202901fe846118fbf724e886a78119f6d1618ad71528b8ab2d20ff9c3c312b`
- real-round durations: 85.265 s + 85.266 s + 85.266 s = **255.797 s**
- first save SHA256: `86295031fb5b42c0e424dc52e1e7262105e829b1cc5f16fbd300d86d93c90c1a`
- both reloads confirmed same listed input save SHA before continuing.
- material errors: **0**

G7 = **PASS_PROFILE**. G6/G8 remain pending; public incompatible/fix warning still controls promotion.

## Anomalous Artefacts — PASS_PROFILE

Job **147653416924** — SUCCESS.

- profile: `QYZ_WORLD_G7_ANOMALOUS_V1.xml`
- profile file SHA256: `14973882817b791c7a56978d449263c52988c69256516ca88d96ac0284d7a8d0`
- profile semantic SHA256: `4ad8792f15164f190a517e880f46937ad3b2733555cf780cbfb730572781482a`
- load plan SHA256: `b291ee5dfd21c0dd153636cc7be820366ace8635c91e7b2eff8a43f442728bda`
- materialized config SHA256: `37118b9a26dfb1ab1f2ddb335d9b9a8cc1291a4e651d7d29a825485384d40030`
- server exe SHA256: `0c202901fe846118fbf724e886a78119f6d1618ad71528b8ab2d20ff9c3c312b`
- real-round durations: 85.266 s + 85.281 s + 85.266 s = **255.813 s**
- first save SHA256: `913b200cf074dd8e202fd7177a7f4efd5054fc99295ed649f3c844137b393c4e`
- both reloads confirmed same listed input save SHA before continuing.
- material errors: **0**

G7 = **PASS_PROFILE**. Specialized objective G4, G6 and G8 remain pending.

## More Content for Europa — PASS_PROFILE

Job **147653416925** — SUCCESS.

- profile: `QYZ_WORLD_G7_MORE_CONTENT_V1.xml`
- profile file SHA256: `3609bcbe2a12a9a8f9d685712154e108a72326c11dc84eef36b0118b141d2155`
- profile semantic SHA256: `93b8c7ab6547244d062a87437db0bf3139bb352230cd740489f9cf5894ca7724`
- load plan SHA256: `ca565ced30bd7cc98682d60134551528e3f895178d262a0481ecee14fd624c63`
- materialized config SHA256: `863cb24a3038485613ab60838c2fee6a89914df9c555dbb698f416768666d70a`
- server exe SHA256: `0c202901fe846118fbf724e886a78119f6d1618ad71528b8ab2d20ff9c3c312b`
- real-round durations: 85.265 s + 85.281 s + 85.266 s = **255.812 s**
- first save SHA256: `b0cf9645cb6f870ea477a207ff12b49fb40a22079cc6613f10c1bd0ee86489ac`
- both reloads confirmed same listed input save SHA before continuing.
- material errors: **0**

G7 = **PASS_PROFILE**. G6/G8/client-visible localization surfaces remain pending.

## Shared correction

The first candidate-G7 attempt was contaminated by the world branch's obsolete
`QYZ ADV Beacon CN Runtime 1.0`, whose Lua had an unfinished string. The
authoritative run above uses the canonical validated `QYZ ADV Beacon CN Runtime 1.4`
copied exactly from main. The successful run supersedes the contaminated first attempt.

No result in this document claims A->B->C location transition, player combat feel,
GUI/input acceptance, or final strong fleet/military composition.
