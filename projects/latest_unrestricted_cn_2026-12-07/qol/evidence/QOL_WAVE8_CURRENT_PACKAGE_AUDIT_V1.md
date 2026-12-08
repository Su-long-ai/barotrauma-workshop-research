# QOL Wave8 current-package audit V1

Every positive decision below uses an actual current Workshop payload captured in the independent SteamCMD worktree. Historical ranking data was used only for discovery.

## 2848335074 — No Role Balance v2
- 1.0.6 / declared game 1.6.17.0
- 3 files
- one Jobs XML with six complete vanilla Job overrides: captain, engineer, mechanic, security officer, medical doctor, assistant
- copied surfaces include skill presets, item sets and autonomous objectives

**HOLD_FULL_JOB_DEFINITION_OVERRIDES**. Tiny package size does not mean low conflict.

## 3701257910 — Simple Scannable Plants
- 1.1 / declared game 1.12.7.0
- exactly 2 files: `filelist.xml`, `MakeScannableEvent.xml`
- 0 Override, 0 Lua, 0 C#, 0 DLL
- two additive EventSets
- at level start: tags attached items carrying `plant` with `ore`
- every 10 seconds: removes `ore` from plant items that no longer have a parent inventory

**OPTIONAL_TEST_NEAR_MAIN_WORLD_SCAN**. This preserves vanilla/modded plant definitions and wins globally over the older Lua scanner candidate.

## 3297568863 — Diving Suit Light Adjustment
- 1.0.3 / declared game 1.6.17.0
- one Override wrapper, but it contains full copied suit definitions, not a narrow light-only delta
- includes divingsuit / abyssdivingsuit / combatdivingsuit / slipsuit / PUCS-style definitions
- current Enhanced Armaments itself overrides `combatdivingsuit`

**HOLD_EA_SUIT_OVERRIDE_CONFLICT**.

## 3258325564 — Enhanced Medical Operation
- live package: 2.1 Emergency Fixes for newest Patch / game 1.15.34.1
- 240 files
- 59 additive definitions
- 575 Override children
- current text payload: English 588 keys only
- broad health/medical/armor gameplay replacement

**OPTIONAL_MAJOR_MEDICAL_PROFILE_CN_BLOCKED**. It is a separate medical overhaul, not a default-QOL addition.

## 2989335840 — 12 Slots++ Deconstructor+Fabricator+Medical
- 1.0.3 / declared game 1.2.8.0
- 3 files
- full fabricator/deconstructor/medical-fabricator layout replacement through XML

**HOLD_FABRICATOR_FULL_OVERRIDE_STALE_UI** under the accepted BetterFabricatorUI lane.

## 3457759775 — Press R to Reload GE Compatible Patch
- 1.0.4 / declared game 1.8.7.0
- 3 files
- 0 content Override
- one Lua patch on `Barotrauma.Character.Control`

**WITH_GUNS_ENHANCED_PROFILE_ONLY**. The neutral Enhanced Armaments lane uses current Press R 3413495302 instead.

## 3689560523 — Neurotrauma In-Game Guide
- 1.0.24 / declared game 1.12.7.0
- 58 files
- client guide/search/chat/pause UI
- keyUpdate hook plus chat/pause/game-screen GUI patches
- intended for Neurotrauma ecosystem

The package visibly advertises Simplified Chinese, but actual current parity is incomplete; see `NT_GUIDE_CN_PARITY_V1.md`.

**OPTIONAL_WITH_NTCS_CN_PARTIAL**. Do not add to Neutral.
