# Research State — 2026-12-07

## Candidate-source rule

The merged dual-leaderboard universe is the only source of **root/base mods**:

- Top Rated All Time top 1000.
- Total Unique Subscribers top 1000.
- Overlap: 512 IDs.
- Union: 1,488 root Workshop IDs.

The older 5,243-item ecosystem survey remains background only and cannot introduce independent root mods.

### Support closure is allowed outside 1,488

An eligible root may bring along pool-external:
- dependencies/frameworks;
- author-declared Required items;
- Chinese/localization packs;
- compatibility patches;
- current fixed forks/hotfixes;
- directly linked support modules needed for the selected root to work as intended.

These do not become independent candidates. Their authority comes from an in-pool root.

See:
- data/candidate_universe/SUPPORT_CLOSURE_POLICY.md
- data/candidate_refresh_2026-12-06/SUPPORT_CLOSURE_V1.csv

## Corrected 1,488 staging

Live Steam metadata was refreshed for all 1,488 root IDs.

After fixing false obsolete detection:
- 1,023 content/QOL/mechanics candidates.
- 308 primarily submarine candidates.
- 83 explicit obsolete/outdated/unmaintained candidates.
- 45 patch/support items.
- 25 translation/localization items.
- 4 framework/library items.

Stage counts:
- 499 REVIEW_NOW.
- 832 HOLD_SECONDARY.
- 74 SUPPORT_SEPARATE.
- 83 DROP_OBVIOUS.

## Support-closure recoveries

### ConditionBarsForInteractionLabels

Root:
- 3471496395 — inside 1,488.

Verified support:
- 3847124130 — ConditionBarsForInteractionLabels (Fixed), pool-external support fork.
- requires LuaCs.
- published Nov 27.
- author says the fixed version works with or without the DLC; comments still contain mixed conflict/crash reports.

Decision:
- restored as an A1 isolated test via the fixed fork.
- do not enable the broken original root copy alone.

### BetterHealthUI (Rework)

Root:
- 3231293294 — inside 1,488.

Verified support:
- 3638836658 — BetterHealthUI (Rework) CN Patch.
- direct Required item: BetterHealthUI (Rework).
- translates newer settings/UI changes.
- load order: root first, CN patch after.

Decision:
- restored from language hold to optional QOL test.

### Neurotrauma CS

Root:
- 3744761298 — inside 1,488.

Verified support:
- 3848073208 — NeurotraumaCS汉化补丁.
- posted Nov 29, updated Dec 2.
- author says translation is basically complete and polished.

Decision:
- restored from language hold to an optional **separate deep-medical profile**.
- not default core because it is still a large medical overhaul, not because Chinese support is missing.

### Kubek Advanced AI

Root:
- 3822006749 — inside 1,488.

Pool-external translations are allowed, but the currently located Chinese patch:
- 3831027736 — Kubek's AI 简体中文汉化 3.2.10
- targets Kubek 3.2.10 / Barotrauma 1.13.5.0.

Current Kubek material advertises:
- Kubek 3.4.7 / Barotrauma 1.15.34.1.

Decision:
- still held for current Chinese support.
- reason is translation-version mismatch, not candidate-pool policy.

### Enhanced Armaments

Root:
- 2764968387 — inside 1,488.

External direct Chinese patches are allowed support closure.

Current preference:
1. verify a current direct EA-only Chinese patch if possible;
2. otherwise use the current integrated pack 2861028841 as an exact-download/local-mirror fallback;
3. do not use the old standalone 2856700611 as baseline.

## Current operational files

Support-aware operational baseline:
- FIRST_TEST_CONFIG_V4.csv
- FIRST_TEST_CONFIG_V4.md

Support/decision files:
- SUPPORT_CLOSURE_V1.csv
- SECOND_STAGE_TESTS_V2.csv
- MANUAL_DECISIONS_08.csv
- DEPENDENCY_CLOSURE_V2.md
- STATIC_CONFLICT_MATRIX_V1.md
- LOAD_ORDER_V2.csv

V1/V2/V3 files remain history/provenance; V4 is the current candidate/test interpretation.

## Current core roots

Foundation/QOL/performance:
- LuaCsForBarotrauma.
- Shadow Culling.
- Enhanced Loading.
- BetterFabricatorUI.
- Simple Scannable Plants.
- toomanybaro (phased).
- More Orders (phased).
- ConditionBars root + external fixed-fork support (phased).

Arsenal:
- EK Armory Remastered.
- EK Gunnery Remastered.
- EK Utilities Remastered.
- EK Dockyard Remastered.
- Enhanced Armaments.

World/content:
- Barotraumatic.
- T.S.M MISSIONS.
- Baroverhaul.
- Artifacts and Ruins Enhanced.

## World-route correction — 2026-12-08

The older `World/content` list above is provenance, not the current 1.15.34.1 world recommendation.

Current world authority is `projects/world_exploration_2026-12-08/FINAL_WORLD_TIERS_V5.md` + `PROFILE_INDEX_V4.md`:

- **MAIN:** T.S.M MISSIONS, Astrobiology, Barotraumatic, ADV Beacon Stations; vanilla ruins/artifacts for now.
- **MAIN_READY:** New Wrecks + Movable and Sellable Wrecks + Workshop-plugin LuaCs + QYZ New Wrecks CN Runtime. Current 1.15.34.1 startup/Lua, fresh campaign, real round, save creation, 10/10 description-key and 26/26 high-value ItemLabel support gates pass. Generated-wreck positive label hit and M&S client interaction/sync remain before unconditional MAIN.
- **Artifacts and Ruins Enhanced:** `EXPERIMENTAL_DLC_FIX_PENDING`; current Home & Harbor break is being repaired upstream, so it is not strict MAIN.
- **Anomalous Artefacts:** `EXPERIMENTAL_HIGH_VALUE / CURRENT_STARTUP_PASS / LOCALIZATION_GATED`; current-stack startup passes, but current aggregate Chinese support leaves 47 absent keys + 5 overlapping non-Han values and gameplay is not yet proven.
- **DynamicEuropa:** `EXPERIMENTAL_DLC_BLOCKED`; fresh disposable campaigns only.
- **More Content for Europa:** `EXPERIMENTAL_DLC_FIX_PENDING` despite clean static IDs.
- **Europa Ember:** `EXPERIMENTAL_MAJOR_ALTERNATE`; explicit EA/T.S.M compatibility work required.

Current Barotraumatic Chinese closure is already solved by the localization lane: upstream 3073925793 + QYZ delta gives 422/422 visible-key coverage. Do not stack the older temporary translation as an additional authority.

## Optional/support-aware profiles

- BetterHealthUI (Rework) + external CN patch.
- Neurotrauma CS + external NeurotraumaCS CN patch.
- Humanlike AI.
- Kubek Advanced AI after a current Chinese support path is found.
- Press R to Reload.
- ItemOptimizer.
- BaroCraftables (No Overrides).
- visual/theme/job/exosuit profiles.

## Stable exclusions / alternates

- DynamicEuropa: author says not yet DLC-compatible.
- More Level Content [Swan Song]: author says it will not survive the DLC.
- Baroverhaul Classic: alternate to current Baroverhaul.
- EK Turret Vanilla Rework: conflicts with chosen EK Remastered suite.
- Combat Overhaul Legacy: active alternate weapon system, not stacked with EA + EK.
- old Smarter Bot AI branches: outdated.

## Next cloud work

1. Keep root universe fixed at 1,488.
2. Continue support closure only for selected/high-value roots.
3. Resolve current direct EA Chinese support.
4. Look only for a current Kubek Chinese patch; do not search for unrelated AI roots.
5. Update load order after support IDs stabilize.
6. Stop before this turns back into a broad ecosystem crawl.

## Local-test boundary

When the PC is online:
- test root + support closure by phase;
- keep support provenance visible;
- if a fixed fork replaces a broken root copy, never enable both copies unless the fix explicitly requires that;
- validate Chinese coverage, plugin loading and load order separately from root eligibility.
