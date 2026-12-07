# QOL wave 2 deep behavior audit V1

Evidence:
- current-package static audit: **47891958983 PASS**
- deep source/decompile audit: **47893027726 PASS**
- XML semantic audit: **47893320621 PASS**
- QOL route static gate after ConditionBars CN closure: **47892953490 PASS**, **47893194946 PASS**

All statements below are from the current Workshop payloads downloaded by SteamCMD, not the historical candidate-refresh files.

## 3574799606 — More Orders 1.2.2

Current package is materially narrower than old historical More Orders forks:
- 20 files, current declared game 1.15.33.2;
- client source: broadcast keybind/order interception and CrewManager order-strip layout;
- shared source: CharacterInfo/manual-order priority migration and broadcast protocol/policy;
- server source: broadcast receive/apply path;
- current payload contains **no HumanAIController / AIObjective / ShipIssueWorker patch files**.
- default broadcast modifier is LeftAlt; setting is configurable.
- settings expose StaticOrderIconSize, LayoutDiagnostics, BroadcastEnabled, BroadcastIncludeNPCs and BroadcastKey.
- English localization only in the current payload.

Interpretation:
- this is an order-capacity / order-broadcast / order-UI convenience layer, not a general bot-decision replacement;
- therefore it does not duplicate Kubek's AI responsibility by design, but a combined runtime gate is still required because both participate in crew/order gameplay.

Decision: **OPTIONAL_TEST_COMMAND_LAYER_CN_PENDING**.

## 3447054878 — toomanybaro

Current payload:
- 3.µ6.1 Hotfix, declared game 1.12.6.2;
- Simplified Chinese localization present;
- Harmony patches `Inventory.UpdateSlot` and `PlayerInput.Update`;
- default recipe/usage HUD key is O and configurable;
- on load, indexes ItemPrefab/fabrication recipes and deconstruction relations;
- recipe search is demand-triggered and rate-limited to >=200 ms between explicit searches.

Conflict:
- QuickInventoryKeys also patches `Inventory.UpdateSlot`; this is a real shared patch target even though the features differ.
- BetterFabricatorUI patches Fabricator GUI/filter methods, not Inventory.UpdateSlot, so no same-target collision was observed with BetterFabricatorUI.

Decision: **OPTIONAL_TEST_SHARED_INVENTORY_TARGET**. Never promote in the same step as QuickInventoryKeys.

## 2891181800 — Sort Container UI

Current package:
- 1.0.10 / declared game 0.20.16.1;
- six files, client Lua;
- hooks keyUpdate / roundEnd / item.created / think;
- M-key input surface;
- Simplified Chinese strings are actually present in the payload.

Despite the small package, current public feedback includes long-standing freeze/crash reports and some functionality has since been absorbed by newer game/QOL options.

Decision: **HOLD_STALE_CRASH_HISTORY** for the current 1.15.34.1 collection.

## 3603749650 — QuickInventoryKeys

Current package:
- 1.69 / declared game 1.13.4.0;
- four files, very small Lua surface;
- patches `Barotrauma.Inventory.UpdateSlot` and `Barotrauma.CharacterInventory.Update`;
- uses the game's `ShowInteractionLabels` input (Alt by default) + LMB for storage moves;
- number keys 1–0 move/swap hovered-slot items;
- default hands key is OemTilde (~), right-hand key unbound;
- console-only configuration/help strings are English; normal gameplay has little visible prose.

Decision: **OPTIONAL_TEST_HOTKEY_COLLISION**. High value, but isolate from toomanybaro first because both touch Inventory.UpdateSlot.

## 3157899228 — Remove GUI Window Position Restrictions

Current package:
- 3.1.1 / declared game 1.15.33.2;
- built-in plugin style, no Lua hooks and no content definition override;
- exact patches:
  1. `ItemComponent.TryCreateDragHandle` — replaces drag restriction logic;
  2. `Sonar.CreateGUI` — adds draggable handle;
  3. `Steering.CreateGUI` — adds draggable handles;
  4. `GameSession.EndRound` — saves offsets/cleans handles;
  5. `GameSession.LoadPreviousSave` — same cleanup/save path;
  6. `DebugConsole.IsCommandPermitted` — only forces true for commands registered by this mod.
- only added command found: `resetsonarframes`.
- UI context-menu labels use existing item UI localization keys rather than a new English settings panel.
- state persists as FrameOffsets.xml.

Decision: **OPTIONAL_TEST_NEAR_MAIN**. Static scope is clean and UI-only; needs Windows client drag/restart/save smoke before MAIN.

## 3461739344 — Item Finder Mod

Current payload/source:
- client-side Lua;
- hooks `think` and GUI draw/pause-menu paths;
- default toggle key Q; Alt can display distance;
- item searches update on a configurable frame interval and cost scales with configured item IDs;
- settings/search UI contains substantial hard-coded English strings.

Decision: **OPTIONAL_TEST_CN_BLOCKED**. Useful, not dangerous, but lower default value than maintaining a code-level CN fork.

## 3169182250 — All Jobs See Reports

Exact current XML semantic audit:
- two files only, no code;
- `Orders.xml` contains a full `<Override>` of five vanilla report orders:
  - reportfire
  - reportbreach
  - reportintruders
  - reportbrokendevices
  - requestfirstaid
- each replacement hardcodes an `appropriatejobs` list including a snapshot of multiple modded job identifiers.

This is **not** a zero-conflict tiny mod: it owns five report-order definitions and is brittle when another job/order mod changes those definitions. A newer Lua implementation exists publicly that patches `OrderPrefab.HasSpecifiedJob` instead, but it is not admitted here until root/support-closure authority is verified.

Decision: **HOLD_XML_OVERRIDE_CONFLICT** in the default QOL route.

## 2767049553 — Wreck Locator

Exact current package:
- no code;
- one additive item `wrecklocator`;
- spawns with `PreferredContainer primary="wreckreactorcab" amount="1" spawnprobability="1"`;
- sonar target label SOS; active sound range 100000;
- built-in Simplified Chinese;
- no Override.
- public current comments still report some multiplayer / smaller-wreck inconsistencies.

Decision: **OPTIONAL_TEST_CONTENT**.

## Cross-QOL conclusions

- BetterFabricatorUI and Remove GUI: no same patch targets observed.
- BetterHealthUI / Crew Health and Remove GUI: health HUD vs item/sonar/steering GUI; no same targets observed.
- ConditionBars fixed and BetterFabricatorUI: no same target found, but one public fabricator crash report keeps the isolated fabricator regression gate.
- QuickInventoryKeys and toomanybaro: **shared Inventory.UpdateSlot target**; test separately before any combined profile.
- More Orders and old All Jobs See Reports: no same code patch target, but both alter the order experience; old All Jobs also owns five full order definitions, so do not combine by default.
