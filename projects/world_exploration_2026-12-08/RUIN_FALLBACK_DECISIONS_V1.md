# Ruin / artifact fallback decisions V1

Target: Barotrauma 1.15.34.1 / current Home & Harbor state.  
Cloud run: 47880979707. All 6 requested fallback/support packages downloaded successfully.

## Context

Artifacts and Ruins Enhanced remains the preferred **conceptual baseline**, but the current Workshop page is marked incompatible and the author is actively repairing the post-update break. It is therefore isolated in `QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml` rather than used by strict MAIN V3.

The fallback audit asked whether an older root or direct revival/balance fork could safely fill that gap now.

## Result: no safe current replacement

### More Arts (AOCS) — HOLD

Actual package:
- 1,145 files / 51.3 MiB
- modversion 1.516
- filelist gameversion 1.6.17.0
- 503 modeled top-level definitions
- 1 Override root
- broad footprint: items, characters, NPC sets, missions, events, 40 outpost modules and related content

This is not a narrow artifact/ruin substitute. It is an old broad ecosystem. Current public Workshop state is also incompatible. Do not swap it into MAIN just to preserve extra artifacts.

### More Artifacts Chinese patch — HOLD_SUPPORT

- only localization
- filelist gameversion 1.2.7.0
- 921 Simplified-Chinese entries
- only relevant if old AOCS is deliberately tested

### AOCS balanced fork — HOLD_ALTERNATE

Actual package:
- 1,154 files / 51.83 MiB
- filelist gameversion 1.8.7.0
- 503 modeled top-level definitions
- 4 Override roots
- English + Simplified/Traditional Chinese

It shares **502 top-level identifiers** with the original AOCS, including 25 override-involved shared IDs. It is a replacement/fork, never an additive companion.

Its current age and broad scope make it unsuitable as a current MAIN ruin fallback.

### Artifacts extended — HOLD_LEGACY

- filelist gameversion 0.15.23.0
- 8 Override roots
- only 13 files
- old artifact/event/mission edits

Far too old to become a 1.15.34.1 safety replacement.

### Unknown artifacts [Artifacts extended] Revived — HOLD_LEGACY

- filelist gameversion 1.0.13.2
- 8 Override roots
- 17 files

It revives the old concept but remains far behind the current game and has no current-maintenance advantage over waiting for ARE's author fix.

### Ruin Weaponry Overhaul — OPTIONAL_CROSS_LANE / not a replacement

- filelist gameversion 1.13.5.0
- 11 modeled definitions
- 2 Override roots

It expands ruin weapons. It does **not** replace ARE's ruin/artifact/world-content role, so it cannot close the current MAIN gap. Armament value, if desired, belongs to the weapon/ecosystem lane.

## Current ruin policy

**Strict MAIN V3 uses vanilla ruins/artifacts for now.**

This is intentional, not an omission:
1. ARE is isolated until its current DLC fix lands.
2. The audited fallback roots are either incompatible, very old, broad replacement ecosystems, or only weapon additions.
3. Replacing a temporarily broken modern ruin overhaul with a much older broad overhaul would reduce overall stability.

When ARE receives a post-Home-&-Harbor update, rerun the existing semantic/profile lint against the new package and promote it back only after that evidence is clean.
