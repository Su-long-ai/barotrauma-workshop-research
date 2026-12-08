# Global final-release integration sweep — 2026-12-09

This sweep updates the canonical `docs/governance/GLOBAL_MOD_REGISTRY.csv` without re-running route tests and without replacing the registry from any stale long-lived branch.

## Invariants

- B0 remains exactly **23 subscribed / 21 enabled**: 21 `B0_ACTIVE` + 2 `B0_SUB_ONLY`.
- No G6 status was promoted. Canonical G6 PASS count remains **0**.
- Existing stronger states are never downgraded. In particular, branch-side `PASS→UNKNOWN`, `STALE→UNKNOWN`, and other regressions are ignored.
- World G7 route evidence is already present on current main; no duplicate import/test was performed.

## Sources imported selectively

| Source | Registry blob | Rows changed | Policy |
| --- | --- | ---: | --- |
| PR #83 / `governance/global-evidence-migration-round4-rebased3-2026-12-09` | `57adc8d814f868724e7885ce01e883ddab0afb4b` | 69 | Fill only G0/client/drift UNKNOWN or CONDITIONAL holes |
| PR #84 / `route/hostile-g4-g7-import-2026-12-09` | `7c67de7c624d4f296a37555dfcb0defb6db2959e` | 4 | Positive G4/G7 promotions only |
| `integration/fleet-military-continuation-2026-12-08` | `64af50706fbe0de471126b53fb10c218fc06324f` | 11 | Positive G0-G8 promotions + CURRENT evidence only |
| `performance/stability-current-main-2026-12-09` | `62469e0ede6f27f833e92f8ce1a1f8049735e2e3` | 1 | Positive promotions only; failed Rebound runs do not promote |
| `agent/qol-localization-closure-2026-12-08` | `76c7dc39dd6f9bd33a1372548debeb30aa815d36` | 3 | Positive support/runtime promotions only |

## Exact field changes

- **AVP-Aliens** (`workshop:2510534927`) ← PR84/hostile-g4-g7: G4_Behavior:PENDING→PASS_EXACT; G7_Lifecycle:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **JobsExtended** (`workshop:2526236489`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **AVP-Predators** (`workshop:2542258497`) ← PR84/hostile-g4-g7: G4_Behavior:PENDING→PASS_EXACT; G7_Lifecycle:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **Hazardous Reactors** (`workshop:2547888957`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **[Music mod] RIMM Reworked** (`workshop:2728646394`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **高难狩猎** (`workshop:2750789266`) ← PR84/hostile-g4-g7: G7_Lifecycle:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **Enhanced Armaments** (`workshop:2764968387`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source
- **[EA-HI]Animated Barotrauma Lite** (`workshop:2850994195`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Ssparky's Gunnery** (`workshop:2895083880`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source
- **PocketsForAll (Draconis)** (`workshop:2900856197`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **奇点级Singularity** (`workshop:2911269447`) ← fleet-military/latest-positive: G5_Campaign:PENDING→PASS_PROFILE; G7_Lifecycle:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source
- **“暮雨”(沉船）** (`workshop:2931216473`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Touhou Deep Sea Operation Team** (`workshop:2941124988`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **remove particles** (`workshop:2954718814`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **先进装甲AdvancedArmor** (`workshop:2964069479`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source
- **Enhanced Armaments Fuel for the Fire Expansion** (`workshop:2976013863`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G5_Campaign:PENDING→PASS_PROFILE; G7_Lifecycle:PENDING→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **RUSTING STEEL** (`workshop:3014307661`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Fully functional Russian roulette** (`workshop:3031160176`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **很怪的二次元物品strange anime items** (`workshop:3052093612`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Anime Waifu** (`workshop:3100128373`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **The Parliament of the Republic of Stelaconuzum and related parliamentary items 星龙议会资料库** (`workshop:3107625600`) ← PR83/global-evidence-migration: ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→BLOCKED_SOURCE; Evidence:+source; Blocker:classified
- **Arakneas' Mod** (`workshop:3151699889`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **东方潜渊行动组测试4.3** (`workshop:3211134748`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Immersive Ignitables** (`workshop:3217556378`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Arm force out of space [cn][en]** (`workshop:3260877479`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Baroverhaul** (`workshop:3279470465`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **海夜曲级洋誓歌号** (`workshop:3330701878`) ← fleet-military/latest-positive: G5_Campaign:PENDING→PASS_PROFILE; G7_Lifecycle:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **S.A.F.S** (`workshop:3341377109`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source
- **Guns Enhanced** (`workshop:3371925534`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **LabLike (研Like)** (`workshop:3372844565`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Discord Psychosis** (`workshop:3378929372`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Abnormalities** (`workshop:3434408634`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Visual Propellers** (`workshop:3440315368`) ← PR83/global-evidence-migration: ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→BLOCKED_SOURCE; Evidence:+source; Blocker:classified
- **LeCrazyy's Talent Rework** (`workshop:3447049360`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **No Friendly Fire SIG** (`workshop:3479693949`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Tidebreaker Arsenals** (`workshop:3516482057`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G5_Campaign:PENDING→PASS_PROFILE; G7_Lifecycle:PENDING→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source; Blocker:refreshed
- **焚燃** (`workshop:3567252615`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **安德莉亚 德西琳（角色mod）Andrea Desilin (OC character mod)** (`workshop:3570312560`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **东方潜渊行动组Lua补丁** (`workshop:3578631758`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Conquer the Skies** (`workshop:3589292349`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **[LK]THE MOD** (`workshop:3595081653`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **少女前线—战术人形HK416** (`workshop:3644141414`) ← PR83/global-evidence-migration: ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→BLOCKED_SOURCE; Evidence:+source; Blocker:classified
- **九州武库·CBRN拓展（去除武库依赖）** (`workshop:3725855685`) ← PR83/global-evidence-migration: ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→BLOCKED_SOURCE; Evidence:+source; Blocker:classified
- **Ammo Storage** (`workshop:3732248096`) ← fleet-military/latest-positive: G3_Content:NOT_PROVEN→PASS_PROFILE; G8_FinalComposition:PENDING→PASS_PROFILE; Evidence:+source
- **截杀者集团-The Interceptors** (`workshop:3736256518`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Wardrobe** (`workshop:3737903001`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **海鲨号MK1** (`workshop:3744659028`) ← fleet-military/latest-positive: G5_Campaign:PENDING→PASS_PROFILE; G7_Lifecycle:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source
- **Neurotrauma CS** (`workshop:3744761298`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Tactical Sonar [beta]** (`workshop:3755729681`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Hull Deformation - Server Side** (`workshop:3767128024`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **[AIE] 全物品图鉴-All Items Encyclopedia** (`workshop:3770586707`) ← PR83/global-evidence-migration: ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→BLOCKED_SOURCE; Evidence:+source; Blocker:classified
- **明日方舟深海猎人-乌尔比安 /Arknights Abyssal Hunter - Ulpian** (`workshop:3784584133`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Blue Archive 什亭之匣 A.R.O.N.A 去创造独属于我们的奇迹吧 (普拉娜。阿罗娜)** (`workshop:3785777064`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **MUZI's Private Treasure Collection MUZI's自用宝藏包** (`workshop:3790339422`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Enhanced Pirates and Faction Bounty** (`workshop:3790825866`) ← PR84/hostile-g4-g7: G7_Lifecycle:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **Multiplayer Character Switch** (`workshop:3792099006`) ← PR83/global-evidence-migration: ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→BLOCKED_SOURCE; Evidence:+source; Blocker:classified
- **StarCraft Mod-星际争霸模组** (`workshop:3800111304`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **StationEditor站点编辑器** (`workshop:3803213301`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **MemorySteward** (`workshop:3804378948`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **[BAS] Barotrauma Advance System** (`workshop:3809954794`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Multiplayer Crew Manager V2** (`workshop:3810738450`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Not Dead Yet** (`workshop:3816030968`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **NTCS Cybernetics** (`workshop:3816467889`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **NoMoreRubberbanding** (`workshop:3818688419`) ← performance/latest-positive: G2_Round:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **Radioself** (`workshop:3819343610`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **NTCS Eyes** (`workshop:3820738363`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **NTCS Thermal** (`workshop:3821023763`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Playable Fishs可游玩的杂鱼们** (`workshop:3826207609`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Abyss FM - Play any Music, Song or Video Online, in sync with your crew** (`workshop:3828455887`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **ICEY - 潜渊症** (`workshop:3830243682`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **深渊机甲：机师** (`workshop:3834196212`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **亚托莉-挚爱时光 (Atri - My Dear Moments)** (`workshop:3834866983`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **木卫二深海少女** (`workshop:3837569889`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **PossessAI多人模式自由切人** (`workshop:3839021763`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Real Sonar (Community Update)** (`workshop:3846673823`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **内容包加载应急修复** (`workshop:3846835191`) ← PR83/global-evidence-migration: ClientGate:UNKNOWN→NOT_REQUIRED; Evidence:+source
- **Barotrauma 3D** (`workshop:3847199015`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Better Then Static** (`workshop:3847333999`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **木卫二3D美少女计划（3D Independent Rig）** (`workshop:3849625858`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Barotrauma 2.5D & 3D Ship Editor** (`workshop:3849650272`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Native Multiplayer Crew Manager Home & Harbor V2** (`workshop:3849987876`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **AICRew - a living crew (LLM)** (`workshop:3850056821`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Bastion F 1.06** (`workshop:3850067179`) ← fleet-military/latest-positive: G7_Lifecycle:PENDING→PASS_PROFILE; EvidenceImportState:IMPORTED_PARTIAL→CURRENT; Evidence:+source
- **Crew Mining - AI Mining Order** (`workshop:3850406123`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→BLOCKED; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **Better Singularity Reactor-更好的奇点反应堆自动控制** (`workshop:3850785647`) ← PR83/global-evidence-migration: G0_Package:UNKNOWN→PASS_EXACT; ClientRequired:CONDITIONAL→YES; ClientGate:UNKNOWN→PENDING; DriftState:UNKNOWN→MONITORED; Evidence:+source; Blocker:classified
- **QYZ GunsmithFramework CN Delta 1.0.6** (`support:QYZ GunsmithFramework CN Delta 1.0.6`) ← qol-localization/latest-positive: G1_Load:PENDING→PASS_PROFILE; G2_Round:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **QYZ More Content for Europa CN Delta 1.0** (`support:QYZ MCFE CN Delta 1.0`) ← qol-localization/latest-positive: G1_Load:PENDING→PASS_PROFILE; G2_Round:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed
- **QYZ LuaCs Policy Options CN 1.0.122** (`support:QYZ LuaCs Policy Options CN 1.0.122`) ← qol-localization/latest-positive: G1_Load:PENDING→PASS_PROFILE; G2_Round:PENDING→PASS_PROFILE; Evidence:+source; Blocker:refreshed

## CI / release blockers retained

The open PR inventory red status observed before this sweep is not a registry/content failure: registry, governance, and canonical localization gates pass, while `workflow_run_evidence.py` reports Actions run history as `PARTIAL` and exits fail-closed. This remains a CI/inventory issue to diagnose; it is not converted into release evidence.

The dominant release-wide runtime blocker remains G6 station transition. Existing G6 controlled-smoke and fleet network-witness failures are retained as failures; this sweep makes no G6 acceptance claim.
