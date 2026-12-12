# QYZ ADV Beacon CN Runtime 1.1

Scoped Simplified-Chinese support for Workshop 2544952900 (ADV Beacon Stations).

- 233 exact ItemLabel translations sourced from the current 1.0.116 package audit.
- The engine-owned dynamic token `[CurrentBiomeName]` is intentionally untouched.
- Dynamic numeric status labels are translated by narrowly anchored rules.
- Runtime scope is limited to submarine names beginning with `BeaconStation_ADV`.
- Patches at round start, item creation, and after `set_text` signal updates.
- Six player-support craft receive native `Submarine.Name.*` and `Submarine.Description.*` localization.
- Does not redistribute or modify ADV Beacon `.sub` files.

Source evidence: `cloud_adv_visible/ADV_VISIBLE_TEXT_SUMMARY_V1.json`.

2026-12-12: removed LuaCs Timer.Wait from item.created to prevent StartRound lock inversion.
