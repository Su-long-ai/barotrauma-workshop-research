# QOL + localization evidence import — 2026-12-08

Authority chain for this import:

1. `docs/governance/GLOBAL_MOD_REGISTRY.csv` and `docs/governance/SERVER_ACCEPTANCE_GATES.md` on `main@0e4b0919ab52dd92f912f49d01b7cf62c5f895ba`.
2. QOL route: `agent/qol-ui-campaign-2026-12-08`.
3. Localization closure: `localization/closure-2026-12-08`, generated `2026-12-08T06:02:55.853509+00:00`, **275 audited targets**.
4. Integration evidence is reused only where the route or closure already records the exact current profile reaching a real `Round started`.

This file imports existing evidence into the G0–G8 governance model. It does **not** re-run generic discovery and it does not promote client-only behavior from a server result.

## Imported runtime evidence

| Target | Evidence reused | Imported server result | Remaining decisive gate |
|---|---|---|---|
| BetterHealthUI 3231293294 | inherited V4 Windows acceptance | G0/G1/G2 already B0; client accepted | G7 lifecycle; exact future composition drift |
| BetterFabricatorUI 2811300302 | accepted NEUTRAL V4 + current source audit | G0/G1/G2 already B0; client accepted | G7 lifecycle |
| ConditionBars Fixed 3847124130 | integration current profile at `d059fc5549269790eb62651b7bd6408877b81283` | current package/load/real round PASS, 0 material compile/package errors | **LOCAL_GATE** interaction labels, planter/fabricator regression, CN rendering; G7/G8 |
| Crew Health Display 3715230190 | integration current profile at the same commit | current package/load/real round PASS | **LOCAL_GATE** hard-coded English HUD/settings, Alt+U, HUD overlap/perf; G7/G8 |
| AI Gear Up 3851478070 | Actions **47974418989** | standalone and Kubek composition load + real round PASS | G4 bot behavior; G5 persistence; **LOCAL_GATE** F6/profile UI; Kubek SmarterLoadItems ownership |
| Let Me Craft It 3586526700 | Actions **47974418989** | exact 46/46 CN-support composition load + real round PASS | G3 blueprint acquisition/content; G5 campaign persistence; G7/G8 |
| 63 Stack 3775764508 | Actions **47974418989** | isolated profile load + real round PASS | G4 talent/stack behavior; G5 persistence; G7/G8 |
| Press R to Reload 3413495302 | Actions **47976237074** | current package load + real round PASS | **LOCAL_GATE** R input on representative EA weapons; G7/G8 |
| AutoRecycleLoot 3819670743 | Actions **47976237074** | current package load + real round PASS | G3/G4 real loot/economy/Kubek/Barotraumatic behavior; G5/G6/G7/G8 |
| More Orders 3574799606 | current source capture + recommended staging Actions **47978560576** | current composition load + real round PASS | G4 command semantics + Kubek coexistence; **LOCAL_GATE** LeftAlt/order UI; G7/G8 |
| QuickInventoryKeys 3603749650 | B0 profile + recommended staging Actions **47978560576** | B0 G0/G1/G2 retained | **LOCAL_GATE** hotkeys; isolate from toomanybaro shared inventory targets; G7 |
| Medical Icons 3748775860 | live 2.1.1 text capture + recommended staging Actions **47978560576** | exact 37/37 CN support present; composition load + real round PASS | **LOCAL_GATE** menu/icon/persistence; G7/G8 |
| Extra Info Repair Markers 3755568522 | 275-target closure + QOL Wave5 current-package audit | current package and current server/real-round evidence imported by closure | **LOCAL_GATE** visual/perf; rebind configurable LeftAlt before More Orders combination; G7/G8 |
| Level Catchup Crew 3725585101 | 275-target closure + QOL Wave5 current-package audit | current package and server/real-round evidence imported by closure | G4 catch-up behavior, G5 save/late-join/bot persistence, G7/G8 |

Wave 6 artifact: `qol-wave6-runtime`, ID `16128604793`, SHA-256 `d9e1c920126d264d3ef36c72ad4aa49e36c4221695a3c802a9cc56dcc4e7216e`.

Wave 7 artifact: `qol-wave7-runtime`, ID `16130002717`, SHA-256 `531a3683dbe644159fd166b886b0d4cc1b5f9a1572ebd2c0c86c323a2d41fc6b`.

Recommended staging artifact: `qol-staging-runtime`, ID `16130994709`, SHA-256 `4b530714946f0897ee6068f0afbe25539673927dd09119d025fd5ff3687e1d7d`.

## Imported localization closure

The 275-target closure reports:

- 73 CLOSED, 67 LOW_TEXT_OK, 55 PATCHABLE_TEXT, 40 CODE_UI_BLOCKER, 34 REVIEW, 6 DOWNLOAD_FAILED before composition.
- 108 COMPOSED_CLOSED and 92 COMPOSED_TEXT_CLOSED_XML_REVIEW after explicit support composition.
- final static gates: 111 STATIC_CLOSED, 60 VERSION_RUNTIME_GATE, 29 TEXT_GAP, 27 SUB_TEXT_REVIEW, 23 CODE_UI_REVIEW, 5 CODE_UI_BLOCKER, 5 DOWNLOAD_RETRY_REQUIRED.
- no mandatory filelist dependency gap and no mandatory dependency cycle.
- 99 legacy-version headers remain runtime-gated; version header age alone is not treated as failure.

Existing QYZ support is reused rather than rebuilt. In particular, active QOL closure already includes:

- `QYZ_BetterHealthUI_CN_Delta_2.3.0.2`
- `QYZ_ConditionBars_Fixed_CN_Delta_1.1`
- `QYZ_Medical_Icons_CN_Delta_2.1.1`
- `QYZ_More_Orders_CN_Delta_1.2.2`
- `QYZ_Level_Catchup_Crew_CN_Delta_1.0`
- the Let Me Craft It two-key Safety Harness delta completing the existing Workshop CN patch to 46/46.

## Conflict / load-order facts carried forward

- More Orders uses LeftAlt broadcast; Extra Info Repair Markers defaults to configurable LeftAlt. They must not enter a combined client profile with the same binding.
- QuickInventoryKeys and toomanybaro share inventory update targets; test separately before any composition.
- BetterFabricatorUI owns the preferred fabrication UI lane. Fabricator Stock Display and ItemIO BetterMergeStack share the same Fabricator overlay target and remain alternatives/HOLD unless a dedicated stress profile proves coexistence.
- AI Gear Up + Kubek requires the behavioral configuration gate around Kubek `SmarterLoadItems`; a server round start is not behavioral proof.
- Lua/C# QOL roots retain LuaCsForBarotrauma `2559634234` in dependency closure where required.
- Client rendering, input, HUD overlap and graphical settings are explicitly **LOCAL_GATE**. Dedicated-server success never auto-closes those gates.

## Backlog policy

The pure-text queue is not processed FIFO. HOLD/superseded candidates such as old ConditionBars, All Crew Suit Up, Hotkey Reload-Swap, JanitorPlus and broad-override XP candidates are not patched merely because their text delta is small. Priority is finalized or newly promoted MAIN/OPTIONAL/EXPERIMENTAL roots where a text/code/version/submarine gate blocks actual release value.
