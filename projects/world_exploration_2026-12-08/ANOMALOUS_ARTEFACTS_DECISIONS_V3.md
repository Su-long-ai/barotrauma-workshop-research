# Anomalous Artefacts current-stack decision V3

Target: **Barotrauma 1.15.34.1**  
Root: **3169653196 — Anomalous Artefacts**  
Current root filelist: modversion 1.0.53, gameversion 1.13.5.0.

## Decision

**Tier: EXPERIMENTAL_HIGH_VALUE / LOCALIZATION_CLOSED / CAMPAIGN_PERSISTENCE_PASS / GAMEPLAY_SEMANTICS_PENDING.**

AA remains the strongest tested anomaly/artefact expansion while Artifacts and Ruins Enhanced is DLC-fix-pending, but the old root header and still-unexercised anomaly-specific systems keep it out of default MAIN.

## Localization: closed

The localization lane now composes:
- Workshop 2861028841 as the upstream AA translation source;
- `QYZ Anomalous Artefacts CN Delta 1.0` for the current missing-root delta.

Its composed result reports:
- missing keys: **0**;
- placeholder mismatches: **0**;
- composed conflicts: **0**.

World profile:
`profiles/QYZ_AA_EXPERIMENTAL_V3.xml`.

The dedicated EA Chinese layers stay above the aggregate pack so the aggregate's EA text cannot replace the already-closed EA translation route.

## Current campaign evidence

Workflow **47975019225** on the no-M&S MAIN V6 architecture passed all gates:
- current 1.15.34.1 Dedicated Server;
- Anomalous Artefacts loaded;
- aggregate AA Chinese pack loaded;
- QYZ AA delta loaded;
- New Wrecks loaded;
- M&S absent;
- fresh campaign created;
- initial real round started;
- campaign save created;
- second current-server process loaded that save;
- reloaded campaign automatically resumed a round;
- `campaigninfo` returned campaign status/current location;
- severe runtime/content errors: **0**.

Evidence:
- `cloud_aa_campaign_v3/AA_V3_CAMPAIGN_GATE.json`
- `cloud_aa_campaign_v3/PTY_AA_V3_RELOAD.json`

This closes the former **campaign persistence** gate.

## What still remains

Do not infer full gameplay compatibility from persistence alone. The remaining acceptance surface is AA-specific:
- anomaly missions/events;
- AA NPC/creature spawning;
- artefact effects and hazards;
- fabrication/transmutation/medical items;
- ruin/wreck anomaly interactions.

The entity-instantiation probe is being refined because the server `spawn` command silently ignores nonmatching species names; that probe failure is not currently evidence of an AA crash.

## Promotion rule

AA can move from EXPERIMENTAL_HIGH_VALUE toward OPTIONAL only after representative anomaly entities/effects or missions actually instantiate and operate in a real current-version round without semantic errors.
