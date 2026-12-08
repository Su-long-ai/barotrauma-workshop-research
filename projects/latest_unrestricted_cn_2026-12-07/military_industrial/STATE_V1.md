# Military-industrial route — V1 working state

Branch: `agent/military-industrial-2026-12-08`

The military route now has reproducible current-Workshop static audits, pairwise collision/economy comparisons, language coverage, and Windows Dedicated Server runtime matrices. No live game configuration has been modified.

## Current hierarchy

- **MAIN V1:** Enhanced Armaments + S.A.F.S + AdvancedArmor + Ssparky's Gunnery + Ammo Storage. Full composed 1.15.34.1 runtime PASS; 639 combined unique item IDs; 0 cross-package duplicate Item IDs; 0 shared concrete Override targets.
- **MAIN support:** BetterFabricatorUI.
- **OPTIONAL cleared:** Ammo Storage.
- **OPTIONAL language-closed high value:** FFE + QYZ FFE CN Delta 1.6.12 and Tidebreaker + QYZ Tidebreaker CN Delta 1.0.59. Both current visible Chinese closures are 0-gap and their current runtime profiles pass. Deep sea Warfare / Anomalous Artefacts remain language-gated or lower-priority.
- **Alternative route:** EK Remastered suite; Tidebreaker is runtime-validated on it.
- **HOLD/systemic:** Animated Arms, Spicetrauma Immersive Ammunition, Combat Overhaul Legacy, EK Definitive as an alternative to Remastered.
- **DDA split state:** stock Workshop VCE 2.1.0 remains runtime-blocked on 1.15.34.1. A pinned-source VCE compatibility rebuild now passes current Windows Dedicated Server startup with DDA and 0 material errors; Linux real-round + Windows-client compatibility gates remain active before promotion.

## Decisive current evidence

- EA + SAFS: 0 exact Item-ID overlap, 0 exact Override-target overlap; current server PASS.
- EA + Tidebreaker: 0/0 structural collision; current server PASS. The stale replacement package is no longer used for final language closure: QYZ Tidebreaker CN Delta 1.0.59 closes current English-visible item text to 0 missing and its runtime profile passes.
- EA + FFE: current server PASS. QYZ FFE CN Delta 1.6.12 closes the prior 71 current visible Chinese gaps to 0. Clean real-round A/B tests of both EA/FFE list orders report 0 FFE fabrication-recipe errors.
- EA + Deep sea Warfare: 0/0 structural collision and current server PASS; 445 items / 277 weapon-like. The discovered CN patch covers 248/445 current names and 246 descriptions but misses clearly visible current equipment, so DSW remains English/partial-CN optional rather than Chinese-ready.
- EA + Anomalous: 0/0 structural collision and current server PASS; broader exploration scope remains, and exact audit shows current EA CN patch contributes 0/235 Anomalous item coverage.
- EA + Animated Arms: current server startup PASS but 2,842 direct Override targets and six shared EA Job Overrides; HOLD.
- EA + Spicetrauma Ammo: current server startup PASS but no Chinese and low net value given ammunition behavior overlap; HOLD.
- DDA: current Workshop 0.5.205 has strong native Chinese, 1,198 item IDs, 278 direct Override targets and seven exact shared EA Job overrides. Stock VCE still fails, but the source-rebuild successor has removed the Immutable9 / ItemPrefab.tags / DDA missing-VCE blockers for current Windows Dedicated Server startup. DDA remains an isolated alternative pending Linux real-round + Windows-client compatibility validation and explicit broad-overlap policy.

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


## Successor / hardening evidence

- MAIN and Expanded support-fix real-round gate: **PASS**. AdvancedArmor repair recipe errors 0; SAFS `hide` overlap warnings 0; SAFS duplicate-`hide` warnings 0; AdvancedArmor Repair Tag Bridge reports standard/diving/exosuit ready with `failed=0`.
- `QYZ SAFS Hide Effect Fix 1.15.34.1` and `QYZ AdvancedArmor Repair Tag Bridge 1.15.34.1` are now part of the audited MAIN/Expanded support surface.
- Hostile military bridge Windows + real-round gates: **PASS** for Enhanced Pirates and Enhanced Pirates + Adaptive; 7/7 target NPCs, 18 itemsets, 18 weapons and 36 ammo entries migrated; missing military prefabs none.
- Expanded Military + exact TSM Guanwai real round: **PASS**.
- FFE/EA clean A/B: both list orders reach a real round with 0 FFE recipe errors and 0 hard errors. The earlier FFE missing-ingredient noise came from a hash-invalid diagnostic mutation of the EA Workshop payload.
- DDA source-compat Windows startup: **PASS** using pinned upstream VCE source, 1.15.33.2 publicized server refs + Immutable8 and dependency-first effective package loading. Stock Workshop VCE remains blocked.
- DDA rebuilt VCE compatibility matrix: **PASS for Windows server startup + Linux real round + Windows Client build**. The rebuilt-source route is now `COMPAT_CANDIDATE_ISOLATED`; graphical Windows client gameplay remains an acceptance gate, not a server-runtime blocker.
- Final integrated COMBAT/FLEET gate: **ACTIVE**. Earlier apparent green was rejected after detecting a Kubek/SBAI Linux MoonSharp/DirectoryNotFound user-data-path failure; the strict gate now classifies it as hard failure and tests a narrow Linux path correction.


## DDA source-compat promotion

- Rebuilt-source route status: `COMPAT_CANDIDATE_ISOLATED`.
- Windows Dedicated Server 1.15.34.1: PASS, 0 material errors.
- Linux Dedicated Server 1.15.34.1 real round: PASS, `Round started`, 0 material errors, no external DLL staging.
- Windows VCE Client target: build PASS; graphical client runtime is not yet proven.
- Stock Workshop VCE 2.1.0 remains FAIL and must not be conflated with the rebuilt-source route.
- DDA stays separate from EA MAIN because of its broad item/Override/world/economy ownership.
