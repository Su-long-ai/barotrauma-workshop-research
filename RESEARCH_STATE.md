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

## Important rule corrections from support closure

### ConditionBarsForInteractionLabels

Root:
- 3471496395 — inside 1,488.

The original has current post-Companion breakage reports and a community Fixed fork exists.

Old conclusion:
- fixed fork outside 1,488 => reject.

Correct conclusion:
- a current fixed fork is valid support closure even when outside 1,488.
- ConditionBars may return to the stack once the exact fixed fork/current-version status is verified.
- the original broken root copy should not be enabled by itself.

### Kubek Advanced AI

Root:
- 3822006749 — inside 1,488.

Old conclusion:
- Chinese patch outside 1,488 => language-blocked by policy.

Correct conclusion:
- pool-external Chinese patches are allowed support closure.
- however the currently located Chinese patch 3831027736 targets Kubek 3.2.10 / Barotrauma 1.13.5.0, while current Kubek material advertises 3.4.7 / Barotrauma 1.15.34.1.
- therefore Kubek is still not ready for the Chinese main profile, but the reason is **translation version mismatch**, not candidate-pool policy.
- keep searching only for a current direct Kubek Chinese support item; do not expand root candidates.

### Enhanced Armaments

Root:
- 2764968387 — inside 1,488.

External direct Chinese patches are now allowed if they are current and directly tied to EA.

This means the preferred strategy is no longer constrained to an in-pool translation source. A current EA-only Chinese patch may replace the broad integrated translation bundle if it is better maintained and has a cleaner dependency graph.

The broad integrated pack 2861028841 remains usable as a fallback/source, but its large Required-items graph still makes normal subscription undesirable.

## Current operational baseline

V3 remains a valid conservative root baseline, but support closure has changed the interpretation.

Current files:
- FIRST_TEST_CONFIG_V3.csv / .md
- DEPENDENCY_CLOSURE_V2.md
- STATIC_CONFLICT_MATRIX_V1.md
- LOAD_ORDER_V2.csv

A V4 support-aware baseline should supersede V3 once direct external support items are verified.

## Current core roots

Foundation/QOL/performance:
- LuaCsForBarotrauma.
- Shadow Culling.
- Enhanced Loading.
- BetterFabricatorUI.
- Simple Scannable Plants.
- toomanybaro (phased plugin check).
- More Orders (phased plugin check).
- ConditionBars root retained conceptually, but requires a current fixed support fork before activation.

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

## Stable exclusions / alternates

- DynamicEuropa: author says not yet DLC-compatible.
- More Level Content [Swan Song]: author says it will not survive the DLC.
- Baroverhaul Classic: alternate to current Baroverhaul.
- EK Turret Vanilla Rework: conflicts with the chosen EK Remastered suite.
- Combat Overhaul Legacy: active alternate weapon system, not stacked with EA + EK.
- old Smarter Bot AI branches: outdated.
- Neurotrauma CS: separate deep-medical profile until a satisfactory Chinese support path is chosen.
- large visual/theme/job/exosuit mods: optional profiles.

## Next cloud work

1. Build a support-closure table for selected roots, including pool-external dependencies/translations/fixes.
2. Re-evaluate only decisions previously rejected because support was outside 1,488.
3. Prefer direct/specific support packages over broad bundles with fake/overbroad Required-item graphs.
4. Produce FIRST_TEST_CONFIG_V4 with root IDs separated from support-closure IDs.
5. Do not expand the independent root universe beyond 1,488.

## Local-test boundary

When the PC is online:
- test root + support closure by phase;
- keep support provenance visible;
- if a fixed fork replaces a broken root copy, never enable both copies unless the fix explicitly requires that;
- validate Chinese coverage and load order separately from root eligibility.
