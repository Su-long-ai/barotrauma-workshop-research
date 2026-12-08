# Astrobiology exact scoped G3 acceptance — 2026-12-09

This imports the already-completed Astrobiology half of Actions run `48153586081`; **no runtime is repeated**.

## Exact identity

Workshop `3745737955` is the current B0 Astrobiology payload:

- declared version: `1.0.30`
- files: `35 / 35`
- expected tree SHA-256: `36f11030386d106f3117f1813f30d36cd80c8bed78865981bc3a504d4bdb6d22`
- actual tree SHA-256: the same
- manifest/filelist identity: MATCH

## Trigger-chain provenance

The current package filelist registers both:

- `Characters/Pelagica/Pelagica.xml` as a Character file; and
- `AstrobiologyEvents.xml` as RandomEvents.

The trigger-chain audit found `EventSet identifier="pelagicaswarm"` in `AstrobiologyEvents.xml` with a nested `MonsterEvent characterfile="Pelagica"`. The current Pelagica definition reports `SpeciesName="Pelagica"`.

The prior blind natural-generation sweep therefore failed to prove **frequency**, not content registration.

## Runtime content instance

In a real Barotrauma **1.15.34.1 travel round**, the deliberately scoped game command `spawn Pelagica outside`:

- created the Pelagica ragdoll/colliders/joints;
- created its Alien Blood inventory content;
- produced a live server-side Character observed by the Lua evidence overlay as
  `astro_species=pelagica`;
- produced zero severe/material runtime errors.

The standalone receipt `ASTRO_SCOPED_G3.json` has `pass=true`.

The aggregate workflow later failed only because the Beacons half attempted the client-only `forcebeacon` command through dedicated-server CLI. That does not invalidate the independently recorded Astrobiology sub-receipt.

## Decision

Per `SERVER_ACCEPTANCE_GATES.md`, G3 requires at least one representative content instance exercised through a normal or deliberately scoped game path. This exact current payload therefore moves:

`G3_Content: NOT_PROVEN -> PASS_EXACT`.

This does **not** claim natural Astrobiology event frequency, balance, or optional graphical-client quality.
