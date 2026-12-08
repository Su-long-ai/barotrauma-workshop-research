# QOL Windows client acceptance queue V1

This queue is derived from the current QOL branch and current integration evidence. It is intentionally **not** executed while Barotrauma or DedicatedServer is running. Use `scripts/qol_staging_windows.ps1`; the controller is fail-closed and has validated `Recommended`, `Kubek`, `MissingNo`, and `NoDebug` variants.

## Priority 1 — Recommended combined staging

Variant: `Recommended`.

Goal: one end-to-end Windows client acceptance for the actual recommended low-interference stack.

Must cover in one campaign session:
- client startup with C# enabled and no material package/compile/unhandled/fatal errors;
- BetterHealthUI inherited behavior remains intact;
- ConditionBars interaction labels and planter state;
- open fabricator repeatedly and fabricate/deconstruct representative vanilla + Enhanced Armaments items;
- BetterFabricatorUI search/filter and Chinese/pinyin behavior;
- QuickInventoryKeys hotkeys and inventory hover/swap;
- All Jobs Lua report visibility;
- Medical Icons pause-menu entry, settings, item-created/item-removed updates, icon apply/reset;
- More Orders command strip/broadcast with normal bots;
- Press R reload on vanilla and representative Enhanced Armaments weapons;
- Simple Scannable Plants scanner behavior;
- save, reload, full client restart, reopen campaign.

Promotion criterion: no material errors, no stuck UI/input, no persistent overlay leakage, no save/restart regression, and no obvious frame-time/interaction degradation attributable to the staging additions.

## Priority 2 — No Debug Console On Errors

Variant: `NoDebug`.

Root: 2807566753.

Use a benign/reproducible client error that normally calls `DebugConsole.ThrowError` without requesting a message box.

Verify:
1. with debug console initially closed, the error is still logged but the console remains closed;
2. with debug console initially open, it stays open;
3. a path with `createMessageBox=true` is not suppressed/changed;
4. disabling/removing the profile restores vanilla behavior;
5. no input focus or GUI-state leak after repeated errors.

If all pass, this candidate is eligible for MAIN/recommended-staging consideration because its exact code surface is presentation-only.

## Priority 3 — Missing No real failure reproduction

Variant: `MissingNo`.

Root: 3716489248.

Server/round compatibility is already PASS. Client acceptance must exercise the behavior the mod exists to change.

Verify:
- deliberately produce or faithfully replay a missing entity/event ClientNetError 0 or 1;
- confirm the client continues processing instead of returning to menu/crashing;
- confirm warning appears once/appropriately rather than spamming;
- confirm entity-event sequencing recovers on subsequent valid events;
- exercise at least one non-0/1 client error and verify vanilla handling still occurs;
- multiplayer reconnect/round transition after the recovered error;
- decide localization/UX treatment for the hard-coded English/profane warning before any Chinese-first MAIN promotion.

## Priority 4 — Recommended staging + Kubek 3.5.5

Variant: `Kubek`.

Current Workshop root is Kubek 3.5.5 / 1.15.34.1 and the 3.5.5 CN overlay is 309/309. The prior 3.5.4 server/true-round pass is historical; use the new 3.5.5 runtime revalidation before treating composition as current.

Client behavior focus:
- More Orders issue/reprioritize/broadcast while Kubek AI is active;
- Kubek bot combat/repair/medical behavior remains responsive;
- no duplicated/looped order issue;
- QuickInventoryKeys/Press R hotkeys do not steal order input;
- save/reload and bot state after restart;
- short combat/repair stress for client frame-time and UI responsiveness.

This is a semantic/behavior gate, not another package-load test.

## Priority 5 — isolated near-MAIN stragglers

Only after the combined stack is healthy:
- Remove GUI Window Position Restrictions: drag/move item/sonar/steering windows, end round, reload, restart.
- Medical Icons: persistence and texture reset edge cases if the combined pass did not cover them sufficiently.
- Extra Info Repair Markers: isolated visual/performance test, then rebind away from LeftAlt before More Orders.
- AI Gear Up: persistence/oxygen/fuel/bot profiles; with Kubek, use isolated copied config with `SmarterLoadItems` disabled.
- Level Catchup Crew: long-campaign/bot/late-join/missionCompleted progression.

## Explicit non-goals

Do not spend client acceptance time on default-HOLD roots unless a new regression forces reevaluation:
- Don't Crash — broad lifecycle exception suppression.
- NetworkTweaks — global network policy.
- Sort Container UI — stale/crash history.
- old XML All Jobs — broad order overrides.
- broad inventory/medical overhauls and other major-profile candidates.

This queue favors promotion value and information gain over checking every candidate equally.
