# Chinese bindings V1

Goal: bind Chinese support **per selected mod**, avoiding stale global language overrides and translation packs that drag unrelated gameplay dependencies.

| Root | Chinese status | Selected binding | State | Reason |
|---|---|---|---|---|
| Vanilla / Home & Harbor | official current Simplified Chinese | none | USE_OFFICIAL | Avoid stale whole-game overrides in default |
| 2518816103 Barotraumatic | external current CN | 3073925793 Barotraumatic汉化 | SELECTED | Updated 2026-11-07; explicitly says place above Barotraumatic; Creature Pack already integrated |
| 2852411866 T.S.M MISSIONS | native Simplified Chinese | none | SELECTED_NATIVE | Root is Chinese-friendly |
| 3218219821 Artifacts and Ruins Enhanced | Simplified Chinese credited in root | none | SELECTED_NATIVE | No extra patch needed in base profile |
| 2811300302 BetterFabricatorUI | Chinese-friendly/native support | none | SELECTED_NATIVE | No separate patch required |
| 2764968387 Enhanced Armaments | external CN | 3736991687 Enhanced Armaments完全汉化 | PROVISIONAL_SELECTED | Newest clean standalone 'complete' candidate found; updated 2026-10-20; EA has newer upstream updates so smoke-test new strings |
| 2764968387 Enhanced Armaments | external CN fallback | 3733675431 EA中文（包括繁体）汉化补丁3.0 | FALLBACK | Explicitly covers EA text files through 2026-10-04; admits some non-text-file strings may remain English |
| 3744761298 Neurotrauma CS + current C# addons | external CN | 3850130219 Neurotrauma C# Addons 汉化（简中） | PROFILE_SELECTED | Updated 2026-12-06; explicitly for game 1.15.34.1; pure text; states coverage of NTCS base + 12 C# addons / 1631 entries |
| 3744761298 Neurotrauma CS | external CN alternative | 3848073208 NeurotraumaCS汉化补丁 | PROFILE_ALTERNATIVE | Updated 2026-12-02; says base translation essentially complete and polished |
| 3822006749 Advanced AI | none current verified | — | HOLD_CN | Root is 3.5.0 / 1.15.34.1; old linked Chinese patch targets 3.2.10 / 1.13.5 |
| 3846673823 Real Sonar Community Update | inherited/native Simplified Chinese | none | PROFILE_SELECTED_NATIVE | Community port preserves original content/localizations; original Real Sonar had Simplified Chinese integrated |
| 3755729681 Tactical Sonar | external CN | 3816533832 Tactical Sonar 简体中文补丁 | PROFILE_SELECTED | Current 2026-10 patch |
| 3847199015 Barotrauma 3D | external CN | 3850639038 Barotrauma 3D 汉化补丁 | PROFILE_SELECTED | Updated 2026-12-04; covers 146 settings/UI strings; load below root |
| 3279470465 Baroverhaul | external CN | 3272104490 Baroverhaul SimplifiedChinese Localization | PROFILE_SELECTED_REVIEW | Keep with overhaul profile; verify text delta because root is actively updated |
| 3231293294 BetterHealthUI (Rework) | external CN | 3638836658 CN Patch | PROFILE_SELECTED_REVIEW | Root first, patch after; patch is older and UI root has recent issue reports |

## Explicit non-default language packs

- 2965506707 中文优化-[Optimized for Simplified Chinese]: **OPTIONAL_CN_POLISH**, not default. Last updated 2025-06-05 while target is 1.15.34.1 + Home & Harbor; as a whole-game text override it has too much stale-DLC risk.
- 2861028841 老虎脱粒机汉化整合: **OPTIONAL_ECOSYSTEM_TRANSLATION**, not a clean selective binding. It is extremely current, but its Steam Required Items span many unrelated gameplay mods; enabling it would contaminate a neutral collection's dependency closure.
- 2856700611 old Enhanced Armaments 中文补丁: **EXCLUDE_STALE_BASELINE**. It is from 2024 and current comments report broken ammo/current EA mismatches.

## NTCS note

3850130219 is preferred for the deep-medical profile because it is explicitly versioned to 1.15.34.1 and covers the new C# addon family. Do not stack 3850130219 and 3848073208 blindly: both cover NTCS base strings, so first test the comprehensive package alone.
