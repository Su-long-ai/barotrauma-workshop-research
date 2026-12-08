# Anomalous Artefacts decision V5

Target: Barotrauma 1.15.34.1  
Workshop: 3169653196 — Anomalous Artefacts

## Decision

**Tier: OPTIONAL_ANOMALY / CURRENT_RUNTIME_PROVEN.**

AA is promoted out of EXPERIMENTAL for this curated collection. It is still not default MAIN because it is a large, theme-heavy anomaly/SCP-style expansion and the public Workshop page remains marked incompatible. The direct current-version evidence, however, now covers the important technical surfaces strongly enough for an opt-in profile.

## Closed evidence

### Current campaign
- fresh campaign creation: PASS;
- real initial round: PASS;
- save written: PASS;
- second current-server process reload: PASS;
- current location restored: PASS;
- M&S absent;
- severe errors: 0.

### Localization
Selected composition:
- Workshop 2861028841 aggregate AA support;
- `QYZ Anomalous Artefacts CN Delta 1.0`.

Composed current root coverage:
- missing keys: 0;
- placeholder mismatch: 0;
- conflicting delta keys: 0.

### Representative creatures
6/6 current AA species instantiated in a real 1.15.34.1 round:
- `scp_aa019creature`
- `scp_aapsionicmoss`
- `scp_aa106`
- `scp_aaradmoss`
- `scp_artefactcrab`
- `aa280`

Severe errors: 0.

### Representative artifacts / devices / medical / hazards
Current package parser found 235 AA item prefabs.

12/12 representative objects instantiated and emitted `item.created` in a real round:
- `scp_psiartifact`
- `scp_bloodartifact`
- `scp_pumpartifact`
- `scp_aatransmutator`
- `scp_aatransmutationblueprint`
- `scp_aastarpodspawner`
- `scp_aacoagulant`
- `scp_aacigarette`
- `scp_aamedblueprint`
- `scp_nervegrow`
- `scp_coriumleakspawner`
- `scp_toxplantspawner`

Item-not-found: 0. Severe errors: 0.

### Missions and scripted events
Run **47983866897** on Dedicated Server 1.15.34.1:

All 7 AA mission prefabs selected by the current package were present in the actual runtime registry:
- `scp_anomalousartifactruin` — Salvage
- `scp_anomalousartifactcave` — Salvage
- `scp_killpsimosses` — Monster
- `scp_rescuescavsfreeman` — OutpostRescue
- `scp_killscavs035` — AbandonedOutpostAssassinate
- `scp_killscavs` — AbandonedOutpostAssassinate
- `scp_escortscav` — Escort

All 4 AA scripted events were recognized and **actually initialized** using the game's own `triggerevent` command:
- `missionevent_aaescortscav`
- `missionevent_aapsimosses`
- `missionevent_aasalvageartifact`
- `missionevent_aasalvageartifactcave`

Invalid event IDs: 0. Condition-blocked events: 0. Severe errors: 0.

## Optional profile

Use:
- `profiles/QYZ_WORLD_AA_OPTIONAL_V1.xml`

This profile is based on MAIN V6, contains no M&S, retains the QYZ New Wrecks CN runtime, and keeps the dedicated EA Chinese layers above the aggregate AA/EA translation support.

## Why it is OPTIONAL, not MAIN

The remaining reason is **collection design**, not a known current technical blocker:
- AA changes the tone and content density substantially;
- its anomaly/SCP-style mechanics are not universally desired;
- the Workshop page still advertises an incompatible state despite direct current 1.15.34.1 evidence passing our selected stack.

Default MAIN therefore stays broad and stable; AA is a high-value opt-in ecosystem.

## Evidence

- `cloud_aa_campaign_v3/`
- `cloud_aa_entity_probe/AA_ENTITY.json`
- `cloud_aa_item_probe/AA_ITEMS.json`
- `cloud_aa_mission_event/AA_MISSION_EVENT.json`
- run 47983866897
