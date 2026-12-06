# First Test Configuration V1

This is the first bounded install/test configuration for the latest stable Barotrauma project. It contains **20 Workshop items**, all inside the fixed 1,488-ID dual-leaderboard universe.

The goal is not to enable all 20 at once. Add one phase at a time so failures remain attributable.

## Phase A — Foundation / QOL / performance (8)

1. LuaCsForBarotrauma — 2559634234
2. Shadow Culling — 3621263586
3. Enhanced Loading — 3623124595
4. ConditionBarsForInteractionLabels — 3471496395
5. BetterFabricatorUI — 2811300302
6. toomanybaro — 3447054878
7. Simple Scannable Plants — 3701257910
8. More Orders — 3574799606

Acceptance:
- Game reaches main menu and a fresh campaign without red mod-loader errors.
- Load a level, leave/enter an outpost, fabricate/deconstruct, use scanner and crew orders.
- Check that More Orders does not create unacceptable English during normal play.
- Record baseline loading time / FPS / Update+Draw once with and once without Shadow Culling + Enhanced Loading if performance looks suspicious.

## Phase B — Arsenal (7 more; total 15)

9. EK Armory Remastered — 2995424153
10. EK Gunnery Remastered — 3000949045
11. EK Utilities Remastered — 3008781099
12. EK Dockyard Remastered — 3012187347
13. Enhanced Armaments — 2764968387
14. Bullet Collision Fix — 3728965716
15. 老虎脱粒机汉化组整合补丁 — 2861028841

Acceptance:
- Spawn/fabricate representative EK and Enhanced Armaments items.
- Test magazines, reloads, inventory, turret ammunition and fabricators.
- Verify Enhanced Armaments current visible strings are sufficiently Chinese through the integrated patch.
- Do not add Press R to Reload yet; keep reload behavior attributable to the arsenal mods themselves.

Translation/load notes:
- Integrated Chinese patch pack was updated 2026-12-06 and explicitly supports Enhanced Armaments.
- Its author says to load it client-side and place it at the very bottom of the mod list.
- EK Remastered modules include Simplified/Traditional Chinese.
- EK Utilities author says to place EK Utilities Remastered above Barotraumatic if both are enabled.
- EK Dockyard author says to place it above mods that override ores if that issue applies.

## Phase C1 — Barotraumatic (2 more; total 17)

16. Barotraumatic汉化 — 3073925793
17. Barotraumatic — 2518816103

Acceptance:
- Fresh campaign starts and generates normal missions/wrecks/ruins.
- Verify creature/event spawning does not throw errors.
- Check newest December Barotraumatic content for untranslated strings.

Load note:
- Chinese patch author currently recommends placing the translation above Barotraumatic.
- Barotraumatic author says mods editing spawn lists / Event Manager / vanilla afflictions should come below Barotraumatic.

## Phase C2 — T.S.M MISSIONS (total 18)

18. T.S.M MISSIONS - 问君此去几时还 — 2852411866

Acceptance:
- T.S.M mission/faction content appears.
- Select at least one T.S.M mission and confirm its creatures/events are mission-scoped as described.
- Verify Chinese text and save/load.

## Phase C3 — Baroverhaul (total 19)

19. Baroverhaul — 3279470465

Acceptance:
- Inspect all job talent trees.
- Start/complete a simple mission and save/reload.
- Verify Chinese talents/items and no obvious collision with T.S.M / Barotraumatic.
- Use current Baroverhaul, not Baroverhaul Classic.

## Phase C4 — Artifacts and Ruins Enhanced (total 20)

20. Artifacts and Ruins Enhanced — 3218219821

Acceptance:
- Find/test a ruin or artifact path.
- Verify artifact research/technology UI and Chinese text.
- Check for ruin-item conflicts with the selected world stack.

## After baseline is stable

Test these one at a time:

- Humanlike AI — 3843293549: best low-visible-text AI candidate inside the 1,488 universe; verify Home & Harbor behavior.
- Press R to Reload — 3413495302: test only after Enhanced Armaments is stable, because EA has its own custom reload mechanics.
- ItemOptimizer — 3706355579: benchmark only after baseline; it optimizes a different runtime layer than Shadow Culling but predates the current DLC.
- BaroCraftables (No Overrides) — 2499918466: safer construction/crafting option; optional.

## Explicitly not in the first baseline

- DynamicEuropa — author says not yet DLC-compatible.
- More Level Content [Swan Song] — author says it will not survive the DLC.
- Neurotrauma CS / Enhanced Medical Operation — separate medical profiles; no satisfactory base Chinese path for the main profile.
- Kubek Advanced AI / Enhanced Autopilot — technically valuable, but their necessary/important visible Chinese path is outside or absent from the fixed 1,488 universe.
- Performance Fix — old/experimental; author says gains may now be limited.
- ProjectEP / PerformanceEnhancement — experimental or multiplayer-oriented.
- Theme/visual packs, extra jobs, exosuits and large balance modifiers — optional profiles only.

## Stop condition

Once Phase C4 passes, the first core is considered assembled. Do not add more mods until the baseline has at least one successful campaign save/load and a short play session with no blocking errors.
