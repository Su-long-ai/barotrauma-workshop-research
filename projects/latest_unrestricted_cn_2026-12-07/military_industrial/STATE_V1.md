# Military-industrial route — V1 working state

Branch: `agent/military-industrial-2026-12-08`

The military route now has reproducible current-Workshop static audits, pairwise collision/economy comparisons, language coverage, and Windows Dedicated Server runtime matrices. No live game configuration has been modified.

## Current hierarchy

- **MAIN:** Enhanced Armaments + S.A.F.S.
- **MAIN support:** BetterFabricatorUI.
- **OPTIONAL cleared:** Ammo Storage.
- **OPTIONAL with language gate:** Tidebreaker Arsenals, FFE, Deep sea Warfare, Anomalous Artefacts.
- **Alternative route:** EK Remastered suite; Tidebreaker is runtime-validated on it.
- **HOLD/systemic:** Animated Arms, Spicetrauma Immersive Ammunition, Combat Overhaul Legacy, EK Definitive as an alternative to Remastered.
- **HOLD/runtime blocked:** Deep Diving Armory because current required VCE is binary-incompatible with the current server.

## Decisive current evidence

- EA + SAFS: 0 exact Item-ID overlap, 0 exact Override-target overlap; current server PASS.
- EA + Tidebreaker: 0/0 structural collision; current server PASS. Main package has no localization, so Tide CN parity is the remaining gate.
- EA + FFE: current server PASS, but native CN direct item coverage is only 38/112 while English reaches 103/112. This is a translation deficit, not a technical compatibility deficit.
- EA + Deep sea Warfare: 0/0 structural collision and current server PASS; 445 items / 277 weapon-like, but no native localization.
- EA + Anomalous: 0/0 structural collision and current server PASS; broader exploration scope and translation patch parity remain.
- EA + Animated Arms: current server startup PASS but 2,842 direct Override targets and six shared EA Job Overrides; HOLD.
- EA + Spicetrauma Ammo: current server startup PASS but no Chinese and low net value given ammunition behavior overlap; HOLD.
- DDA: current Workshop 0.5.205 fixes the older public-source path/version gap, has strong native Chinese, and contains 1,198 item IDs. It still cannot be promoted because current VCE first misses Immutable 9 and, after a controlled injection, fails on the removed/changed `Barotrauma.ItemPrefab.tags` field. DDA also has 278 direct Override targets and seven exact shared EA Job overrides.

## Reproducible outputs

- `workshop_static_v1/`: current major-package catalogs and 20 pair comparisons.
- `supplement_static_v1/`: high-value supplement catalogs and EA comparisons.
- `runtime_v1/`: core military runtime matrix.
- `supplement_runtime_v1/`: FFE / DSW / Anomalous / Animated Arms / Spicetrauma EA-pair runtime matrix.
- `dda_source_audit/`: public-source structural audit for provenance/history.
- `translation_audit_v1/`: target-vs-Chinese-patch exact coverage audit (Tide / EA / Anomalous / FFE).
- reusable scripts: `military_industrial_audit.py`, `military_pairwise_compare.py`, `military_translation_compare.py`.

The next quality gate is no longer generic compatibility scanning. It is Chinese parity for the high-value technically-clean candidates, followed by client-only balance/visual/AI/physical-fit checks for the combinations that survive.
