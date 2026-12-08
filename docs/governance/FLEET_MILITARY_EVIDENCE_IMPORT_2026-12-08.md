# Fleet + Military historical evidence import — 2026-12-08

Branch: `integration/fleet-military-continuation-2026-12-08`

Unified contract:
- `docs/governance/GLOBAL_MOD_REGISTRY.csv`
- `docs/governance/SERVER_ACCEPTANCE_GATES.md`

This import deliberately reuses completed fleet/military work. It does **not** rerun the 2,601-player-vessel broad audit, completed military broad search, or already-proven round-start combinations.

## Fleet evidence inherited

Source branch: `fleet/super-submarines-2026-12-08`

- `projects/latest_unrestricted_cn_2026-12-07/fleet/broad_complete/BROAD_MERGE_STATUS_V4.json`
  - 2,749 source player rows
  - 2,601 deduplicated player vessels
- `projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_main_v1/RESULT.json`
  - tested commit `9675e7af2e17fb986575f67392a3404c8a4b0ab2`
  - seven exact selected vessels reached a real `Round started` with no hard errors/rejections:
    - 3850067179 — Bastion F 1.06
    - 2801643929 — 潜龙级-镇海
    - 3851110956 — CRUX 欧若拉号 MK-X
    - 3116931023 — [LRSS] D-15歼星舰
    - 3330701878 — 海夜曲级洋誓歌号
    - 2911269447 — 奇点级
    - 3744659028 — 海鲨号MK1
- `projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_v1/RESULT.json`
  - exact runtime-accepted profile repeated all seven selected-vessel round starts successfully.
- `projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_dtvn_v1/RESULT.json`
  - the same seven plus DTV-N reached exact selected-vessel real rounds.

Gate import rule for those seven vessels:
- G1 = `PASS_PROFILE`
- G2 = `PASS_EXACT`
- G3 = `PASS_EXACT` because the claimed vessel itself was selected and instantiated in a real round.
- G0 remains unknown unless exact current payload identity/hash is separately imported.
- G5, G6, G7 and G8 remain pending unless a receipt meets the current repository contract.
- Graphical driving feel, GUI, weapon arc usability and measured FPS remain `LOCAL_GATE`.

The old `BLOCKED_MISSING_HOME_AND_HARBOR_PREFAB` labels on workshop 2911269447 and 3851110956 are superseded for round-start purposes: both exact selected vessels passed current-server real-round probes on the fleet branch. This does not waive G0/G5/G6/G7/G8/client requirements.

## Military evidence inherited

Source branch: `agent/military-industrial-2026-12-08`

Exact MAIN profile:
`projects/latest_unrestricted_cn_2026-12-07/military_industrial/profiles/QYZ_TEST_MIL_MAIN_COMPOSED_V1.xml`

It contains:
- Enhanced Armaments 2764968387
- S.A.F.S 3341377109
- 先进装甲AdvancedArmor 2964069479
- Ssparky's Gunnery 2895083880
- Ammo Storage 3732248096
- EA Workshop/local Chinese support
- SAFS hide-effect support
- AdvancedArmor repair-tag bridge

Evidence:
- `military_industrial/main_composed_runtime_v1/RESULT.json`: exact MAIN composed profile started on Windows server with 0 material errors.
- `military_industrial/hardening/support_fixes_round_v1/RESULT.json`: MAIN and EXPANDED support-fixed profiles both reached a real `Round started`, with 0 hard errors, 0 AdvancedArmor repair errors, and 0 SAFS overlap/duplicate warnings.
- `military_industrial/hardening/final_combat_fleet_round_v1/RESULT.json`: expanded military + combat + Guanwai selected-vessel profile reached a real round and the AdvancedArmor bridge reported ready.
- `military_industrial/hardening/ffe_ea_order_ab_v1/RESULT.json`: both EA/FFE orders reached real rounds with 0 recipe/hard errors.
- `military_industrial/CN_DELTA_HARDENING_V1.md`: FFE 1.6.12 and Tidebreaker 1.0.59 local text deltas pass duplicate/empty/markup/drift hardening.
- `military_industrial/DDA_VCE_ABI_HARDENING_V2.md`: preserves stock DDA+VCE failure history and the isolated pinned-source rebuild route; this import does not rewrite stock failure into a pass.

Gate import rule for exact MAIN/EXPANDED members:
- G1 = `PASS_PROFILE` where exact profile load/start evidence exists.
- G2 = `PASS_PROFILE` where the exact profile reached `Round started`.
- G3 remains `NOT_PROVEN` until the claimed weapon/armor/storage/fabrication/shop content is instantiated or exercised through a scoped normal path.
- G5/G6/G7/G8 remain pending.
- Physical rack fit, turret usability, GUI, driving/weapon feel and measured FPS are `LOCAL_GATE`.
- Current latest `Military EK Alternate DDA COMBAT FLEET Round V1` failure is retained as unresolved evidence and is not converted to a pass.

## Next cloud gates

Priority sequence:
1. G0 exact identity/hash import for the active fleet and military payloads.
2. G3 scoped content/economy exercise: fabrication recipes, ammo chains, shop inventory/economy, armor/storage items and ship-gunnery fit signals.
3. G5 campaign create -> run -> save -> clean exit -> second-process reload.
4. G6 two-transition receipt, preferably A->B->C, including location, vessel, inventory/economy/reputation persistence.
5. G7 repeated StartRound/EndRound/load cycles with process/resource/error barriers.
6. G8 rerun in the exact final composition/profile hash.
7. Only graphical-client-only checks are tagged `LOCAL_GATE`; they never stop cloud work on the next candidate.

No user realtime configuration or Steam collection is modified by this branch.
