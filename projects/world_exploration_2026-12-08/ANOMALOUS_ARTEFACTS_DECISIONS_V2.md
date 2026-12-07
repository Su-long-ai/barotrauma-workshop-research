# Anomalous Artefacts current-stack decision V2

Target: Barotrauma 1.15.34.1  
Root: 3169653196 — Anomalous Artefacts  
Current package: modversion 1.0.53, filelist gameversion 1.13.5.0.

## Decision

**Tier: EXPERIMENTAL_HIGH_VALUE / CURRENT_STARTUP_PASS / LOCALIZATION_GATED.**

Anomalous Artefacts is worth preserving as the strongest currently-tested artefact/anomaly expansion while Artifacts and Ruins Enhanced is temporarily DLC-fix-pending, but it does not replace ARE in strict MAIN yet.

## Current runtime result

Cloud run **47891678071** used:
- current Windows Dedicated Server **1.15.34.1**;
- current MAIN_TRIAL world stack;
- Enhanced Armaments;
- Anomalous Artefacts;
- Workshop-plugin LuaCs.

Both of these profiles reached `Server started`:
1. MAIN_TRIAL + EA + AA;
2. the same stack + Workshop 2861028841 Chinese aggregate.

The server loaded Anomalous Artefacts, Enhanced Armaments, ADV Beacon Stations, Movable/Sellable Wrecks, New Wrecks, Barotraumatic, Astrobiology, T.S.M and LuaCs. No AA duplicate-prefab/content-package failure was observed. The only detector hit was the test tree lacking `serversettings.xml`; the server fell back to defaults and continued, so it is not an AA incompatibility.

This closes the **startup/content-parse** gate only. It does not prove anomaly missions, NPC encounters, artefact effects, fabrication, ruin hazards or campaign persistence.

## Static footprint

Current package:
- 234 files
- 56 XML
- 593 English text keys in the current key-based audit
- no built-in Simplified Chinese
- broad surface: items, afflictions, missions, NPCs, random events, wreck/ruin hazards.

Earlier semantic cross-audit found no modeled top-level collision with the selected T.S.M / Astrobiology / Barotraumatic / New Wrecks / Enhanced Armaments world stack. A historical conflict with old Barotraumatic Creature Pack cannot be projected onto the current Barotraumatic root without current evidence.

## Chinese support

Workshop **2861028841** explicitly declares Anomalous Artefacts as an optional dependency and conditionally supplies AA Simplified/Traditional Chinese files.

Measured current coverage:
- AA English keys: **593**
- aggregate CN overlap: **546 / 593 = 92.07%**
- overlap whose value actually contains Han text: **541 / 593 = 91.23%**

The remaining gap contains player-facing names/descriptions, including new artefacts, medicine/equipment, transformation bodies, strange growths and the anomaly documentation SOP. Therefore the aggregate translation is **not enough** for the project's “no obvious English” main-profile rule.

The aggregate also conditionally contains Enhanced Armaments translations. The repository already has a dedicated EA closure with 100% visible-key coverage, so the AA experiment keeps the dedicated EA CN layers **above** 2861028841. The aggregate is used primarily as AA support and must not become the authority for EA translation.

## Profile

`profiles/QYZ_AA_EXPERIMENTAL_V2.xml`

Policy:
- disposable campaign first;
- dedicated QYZ EA / EA CN layers above the aggregate CN pack;
- AA enabled as an experimental content root;
- no promotion to MAIN until the AA visible Chinese gap is closed and gameplay/campaign smoke passes.

## Successor

Send the 47 absent AA keys plus the 5 overlapping non-Han values to the localization lane and build only the delta over 2861028841. Do not copy the aggregate pack's translated text into this branch.
