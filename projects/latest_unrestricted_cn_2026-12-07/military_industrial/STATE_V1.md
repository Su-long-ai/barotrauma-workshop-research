# Military-industrial route — V1 working state

Branch: `agent/military-industrial-2026-12-08`

The military route now has reproducible current-Workshop static audits, pairwise collision/economy comparisons, language coverage, and Windows Dedicated Server runtime matrices. No live game configuration has been modified.

## Current hierarchy

- **MAIN V1:** Enhanced Armaments + S.A.F.S + AdvancedArmor + Ssparky's Gunnery + Ammo Storage. Full composed 1.15.34.1 runtime PASS; 639 combined unique item IDs; 0 cross-package duplicate Item IDs; 0 shared concrete Override targets.
- **MAIN support:** BetterFabricatorUI.
- **OPTIONAL cleared:** Ammo Storage.
- **OPTIONAL with language gate:** Tidebreaker Arsenals (CN replacement only 44/117 current items), FFE (native 38/112; EA CN patch 0/112), Deep sea Warfare, Anomalous Artefacts (current EA CN patch 0/235).
- **Alternative route:** EK Remastered suite; Tidebreaker is runtime-validated on it.
- **HOLD/systemic:** Animated Arms, Spicetrauma Immersive Ammunition, Combat Overhaul Legacy, EK Definitive as an alternative to Remastered.
- **HOLD/runtime blocked:** Deep Diving Armory because current required VCE is binary-incompatible with the current server.

## Decisive current evidence

- EA + SAFS: 0 exact Item-ID overlap, 0 exact Override-target overlap; current server PASS.
- EA + Tidebreaker: 0/0 structural collision; current server PASS. Current Tide CN replacement directly covers only 44/117 current items and is based on older embedded package metadata, so this is technically clean but not Chinese-ready.
- EA + FFE: current server PASS, but native CN direct item coverage is only 38/112 while English reaches 103/112; current EA CN patch contributes 0/112 FFE coverage. This is a translation deficit, not a technical compatibility deficit.
- EA + Deep sea Warfare: 0/0 structural collision and current server PASS; 445 items / 277 weapon-like. The discovered CN patch covers 248/445 current names and 246 descriptions but misses clearly visible current equipment, so DSW remains English/partial-CN optional rather than Chinese-ready.
- EA + Anomalous: 0/0 structural collision and current server PASS; broader exploration scope remains, and exact audit shows current EA CN patch contributes 0/235 Anomalous item coverage.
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

## Second-wave candidate state

- Ssparky's Gunnery: 119 items / 89 weapon-like / 72 ammo-like; native CN 89/119 direct names+descriptions, with missing IDs mostly wreck/loader/blueprint helpers; 0 exact ID/Override collision against EA, EK Gunnery and Tidebreaker.
- AdvancedArmor: 38 armor definitions, exact 1.15.34.1, native CN 33/38 with only hidden durability helpers uncovered; 0 exact ID/Override collision against EA and SAFS; managed DLL mechanics require runtime/client validation.
- VGM: CN 37/38, EA 0/0 exact collision, but semantic vanilla-gun modification remains a compatibility dimension beyond static IDs.
- Ursa: 90 items, EA/SAFS 0/0 exact collision, but CN only 32/90 direct names+descriptions and it is deliberately high-power.
- PolyCorp: 61 items, EA 0/0 exact collision, exact 1.15.34.1; native CN names 29/61, descriptions 21/61.
- LeCrazyy Items: 229 items, no Chinese, one exact EA shared Override target.
- Unusual Guns: 9 top-level items but 774 concrete Override targets; **44 exact shared Override targets with EA**, so it is rejected from additive stacking.

- Full composed runtime: `MAIN_COMPOSED_V1` PASS, server started, material_error_count=0.

## Post-MAIN runtime closure

- FFE local CN delta runtime: PASS.
- Tidebreaker local CN delta runtime: PASS.
- Expanded MAIN + FFE + Tide stack runtime: PASS.
- Expanded static stack: 868 unique Item IDs, 0 duplicate Item IDs; only the three intentional EA↔FFE Job Override targets are shared.
- Local FFE and Tide translation static closure: PASS, 0 English-visible current items missing Chinese in both generated current-version text layers.
