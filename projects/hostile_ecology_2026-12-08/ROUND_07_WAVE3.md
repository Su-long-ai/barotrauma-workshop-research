# Hostile Ecology Round 07 — Windows Wave 3

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

All four jobs in Wave 3 passed the Windows compile/load/startup gate.

## Better Submarine Upgrades — 3786423733
Profile: Barotraumatic + Kubek + Better Submarine Upgrades.

Result: PASS.

The old 1.13.4.0 manifest is not a startup blocker on the current server. It remains an optional scaling-support layer until its enemy/player upgrade synchronization and lifecycle cost are tested with patched Enhanced Pirates.

## Fake Mission — 3844806077
Profile: Barotraumatic + Kubek + Fake Mission.

Result: PASS.

This removes loadability from the risk list, but does not lower the campaign risk very far: the package patches a broad set of CampaignMode / Location / Mission / GameSession / networking / reward paths. Promotion requires a real campaign-save, contract issuance, reputation/reward, and round-transition sequence.

## Anomalous Artefacts — 3169653196
Profile: Barotraumatic + Kubek + Anomalous Artefacts.

Result: PASS.

The 1.13.5.0 manifest does not prevent current stack startup. Since the package has no Lua/C# patch surface, the remaining proof is content behavior: wreck/ruin generation, mission prefabs, loot and text/portrait integrity.

## Time of Sins — 3776732396
Profile: dependency-complete isolated package closure.

Result: PASS.

This is meaningful but intentionally isolated. Its faction-war, mission and equipment scope is too broad to infer compatibility with the current pirate/T.S.M ecology merely from startup. It remains a separate faction-war route, now with proven current-version loadability.

## Consequence

The technical candidate pool is now broad enough that default-stack selection should optimize ecology structure:
- use startup failures to block genuinely broken packages such as raw XCOM/EP;
- do not reject old-manifest pure-content candidates when current Windows proof is clean;
- keep broad campaign rewrites isolated until save/reward/mission lifecycle tests pass.
