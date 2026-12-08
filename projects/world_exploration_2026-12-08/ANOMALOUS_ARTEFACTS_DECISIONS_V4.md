# Anomalous Artefacts decision V4

Target: Barotrauma 1.15.34.1  
Root: 3169653196 — Anomalous Artefacts  
Profile: `QYZ_AA_EXPERIMENTAL_V3.xml`

## Decision

**Tier: EXPERIMENTAL_HIGH_VALUE / LOCALIZATION_CLOSED / CAMPAIGN+ENTITY+ITEM_RUNTIME_PASS.**

AA remains experimental because its public Workshop page is still marked incompatible and its mission/event semantics have not yet been fully exercised on the current DLC build. However, current direct evidence is now much stronger than a simple startup smoke.

## Closed gates

### Localization
The selected support composition is:
- Workshop 2861028841 aggregate Chinese support;
- `QYZ_AA_CN_Delta_1.0` for the current residual keys.

Composed audit:
- current root keys covered;
- missing composed keys: 0;
- placeholder mismatch: 0;
- conflicting delta keys: 0.

### Fresh campaign persistence
Current-server AA V3 campaign gate:
- Dedicated Server 1.15.34.1;
- fresh multiplayer campaign created;
- initial round started;
- real save written;
- second server process reloaded the save;
- current location restored;
- M&S absent;
- zero severe content/Lua errors.

Evidence: `cloud_aa_campaign_v3/`.

### Representative AA creatures
Real-round entity probe instantiated six current AA species:
- `scp_aa019creature`
- `scp_aapsionicmoss`
- `scp_aa106`
- `scp_aaradmoss`
- `scp_artefactcrab`
- `aa280`

Result:
- 6/6 observed;
- zero severe errors.

Evidence:
- `cloud_aa_entity_probe/AA_ENTITY.json`
- `cloud_aa_entity_probe/AA_CHARACTER_PREFABS.json`

### Representative AA items / anomalies
Workflow 47982978822 parsed **235 current AA item prefabs** and selected 12 representative targets spanning artifact, transmutation, medical and hazard surfaces.

All 12 were instantiated in a real 1.15.34.1 round and observed through an `item.created` probe:
- artifacts: `scp_psiartifact`, `scp_bloodartifact`, `scp_pumpartifact`;
- transmutation: `scp_aatransmutator`, `scp_aatransmutationblueprint`, `scp_aastarpodspawner`;
- medical/equipment: `scp_aacoagulant`, `scp_aacigarette`, `scp_aamedblueprint`;
- hazards/spawners: `scp_nervegrow`, `scp_coriumleakspawner`, `scp_toxplantspawner`.

Result:
- created: 12/12;
- item-not-found errors: 0;
- severe errors: 0.

Evidence:
- `cloud_aa_item_probe/AA_ITEM_PREFABS.json`
- `cloud_aa_item_probe/AA_ITEM_TARGETS.json`
- `cloud_aa_item_probe/AA_ITEMS.json`

## Why it is not OPTIONAL yet

The remaining high-value uncertainty is no longer basic compatibility. It is AA-specific gameplay orchestration:
1. current AA mission/event prefabs must be selectable/startable on 1.15.34.1;
2. at least one representative mission/event chain should initialize without a broken target/reference;
3. if the event creates anomaly objects/characters dynamically, those spawned paths should remain error-free;
4. public Workshop incompatibility remains a caution signal until direct semantic/runtime evidence closes the relevant surfaces.

The next gate therefore targets missions/events, not more redundant startup or prefab spawning.

## Promotion rule

Promote toward OPTIONAL only after the current mission/event probe closes with no material runtime failure. Keep the existing isolated profile and do not silently merge AA into default MAIN before that evidence.
