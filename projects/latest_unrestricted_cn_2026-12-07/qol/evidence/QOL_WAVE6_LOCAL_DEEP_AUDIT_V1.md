# QOL Wave6 local deep audit V1

This pass continued from current V4/QOL state using an independent Windows SteamCMD worktree. SteamCMD sometimes returned `Failure` after downloading complete payloads into `steamapps/workshop/downloads/602960/<id>`; those payloads were inspected directly instead of being misclassified as download failures.

The active Barotrauma process was not closed, foregrounded, reconfigured or used for acceptance.

## Decisions

| ID | Candidate | Actual package finding | Decision |
|---|---|---|---|
| 3356750073 | Lootbag | 1.0.4; EN/RU/ZH-CN; additive 100-slot bag | optional only; performance/balance risk |
| 2887170458 | Hotkey Reload-Swap | 2.41; native client plugin; R/J/K/L | HOLD: current source maps QuickStackToStorage through reload config key |
| 2916504564 | Stack Size 62x Lua | tiny Lua; mutates every smallitem stack limit 2–61 to 62 | HOLD global prefab mutation |
| 3775764508 | 63 Stack / Jenga Champion | 1.1 / game 1.15.34.1; native EN/RU/ZH-CN/ZH-TW | OPTIONAL isolated stack/balance profile |
| 3522626080 | ItemIO BetterDeconstructorPush | old native C# Deconstructor reflection/Harmony | HOLD ItemIO-family / low incremental value |
| 3586526700 | Let Me Craft It | 1.3.1; 23 additive blueprint/datapad items + five vanilla blueprint Overrides | OPTIONAL campaign-crafting |
| 3620327957 | Let Me Craft It CN | live patch has 44/46 root keys | WITH_ROOT; QYZ 2-key delta closes 46/46 |
| 2499918466 | BaroCraftables No Overrides | broad craftable-content payload with Simplified Chinese captured | OPTIONAL content review, not default QOL |
| 3741216694 | Human Recycling | four additive deconstruction-yield definitions | HOLD default thematic/balance |
| 2968120662 | More Buyable Exp Medals | old six-item XP economy; hard-coded English | HOLD; Level Catchup Crew is stronger current CN lane |
| 3539579595 | More Distinguishable Textures | visual goal implemented by broad copied vanilla item Overrides | HOLD current EA/content ecosystem conflict |
| 3768475510 | All Crew Suit Up | old Lua F6 automation | HOLD superseded by AI Gear Up |
| 3708348126 | More hat and helmet slots | 24 direct vanilla wearable Item Overrides | HOLD EA/EK ownership conflict |
| 3851478070 | AI Gear Up | 1.2.1 / game 1.15.34.1; native C# client+server; 22/22/22 EN/ZH-CN/ZH-TW; 0 content Overrides | high-value OPTIONAL with Kubek config gate |

## Let Me Craft Chinese closure

The current English root has 46 live text keys. Workshop patch 3620327957 has 44 matching Simplified-Chinese keys and misses only:

- `entityname.blueprint.safetyharness`
- `entitydescription.blueprint.safetyharness`

Current vanilla Simplified Chinese names Safety Harness **安全背带**. Local `QYZ Let Me Craft It CN Delta 1.3.1` supplies only these two missing blueprint keys, yielding exact 46/46 root-key closure without modifying either Workshop package.

## Stacking candidates

62x Lua and 63 Stack solve similar convenience problems with very different blast radius:
- 62x Lua globally changes every loaded `smallitem` ItemPrefab in the affected stack range, including mod content.
- 63 Stack is current 1.15.34.1/native-CN and requires player opt-in before applying persistent ExtraStackSize to selected containers.

Therefore 63 Stack survives as an isolated OPTIONAL; 62x Lua does not enter active QOL profiles.

## Broad-override holds

More hat/helmet slots and More Distinguishable Textures are held because their implementations directly own large vanilla-definition surfaces that overlap the current Enhanced Armaments/EK-rich ecosystem. This is a global compatibility decision, not a manifest-version-only filter.
