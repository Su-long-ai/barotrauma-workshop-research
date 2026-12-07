# Hostile Ecology Round 06 — Windows Wave 2

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

All three independent Windows jobs passed the compile/load/startup gate.

## High Difficulty Hunting — 2750789266

Profile: Barotraumatic + Kubek + High Difficulty Hunting.

Result: PASS.

The package is current-version, definition-only, has no exact Barotraumatic top-level definition collision, and now also has clean Windows stack startup. Compatibility is no longer the main question. Promotion depends on mission-board behavior, rewards, encounter pacing, and aggregate hostile load.

## AVP full stack

Profile:
- Barotraumatic
- Kubek
- AVP-Aliens
- AVP-Aliens CN patch
- AVP-Predators

Result: PASS.

This proves that the old 1.11.5.0 Predators manifest does not by itself prevent the current 1.15.34.1 stack from loading and starting. The remaining gates are the two predator hunting-party missions, Yautja gear/loot, and combined Xenomorph/Yautja spawn pressure.

## Evil Fish That Kills You — 3637873201

Profile: Barotraumatic + Kubek + Evil Fish.

Result: PASS.

Static audit found one exact Barotraumatic top-level collision: `Item::fishscale`. The successful startup proves this is not a hard duplicate-identifier startup blocker. It does not prove which definition wins or whether the boss reward/recipe path resolves correctly, so the candidate remains semantic-gated rather than rejected.

## Route consequence

The hostile route now has several loadable low-code additive layers. Future selection should optimize total ecology quality rather than rejecting every old-manifest candidate:
- high-difficulty mission layer: technically viable;
- full AVP theme layer: technically viable;
- narrow late boss layer: technically viable but one identifier requires semantic resolution.

Behavior, pacing and performance are now the differentiators.
