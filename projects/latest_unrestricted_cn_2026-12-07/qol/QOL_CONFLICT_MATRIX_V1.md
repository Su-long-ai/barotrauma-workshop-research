# QOL conflict / hotkey matrix V1

| Candidate | Input | Main runtime target | Cross-QOL disposition |
|---|---|---|---|
| BetterFabricatorUI 2811300302 | none | Fabricator GUI/filter | MAIN baseline |
| BetterHealthUI 3231293294 | health/settings UI | health UI | accepted OPTIONAL_VERIFIED |
| ConditionBars fixed 3847124130 | base ShowInteractionLabels/Alt behavior | interaction-label draw | isolated; fabricator regression required |
| Crew Health Display 3715230190 | Alt+U | CharacterHUD.Draw + GameScreen.Update | CN-blocked; cross-HUD stress only |
| More Orders 3574799606 | LeftAlt broadcast modifier | SetCharacterOrder / CrewManager order strip / manual order priority | no current AI-controller patch files; Kubek combined gate |
| toomanybaro 3447054878 | O default, configurable | Inventory.UpdateSlot + PlayerInput.Update | **shared Inventory.UpdateSlot with QuickInventoryKeys** |
| Sort Container UI 2891181800 | M | think/keyUpdate/item.created | HOLD |
| QuickInventoryKeys 3603749650 | ShowInteractionLabels(Alt)+LMB, 1–0, ~ | Inventory.UpdateSlot + CharacterInventory.Update | test without toomanybaro first |
| Remove GUI Restrictions 3157899228 | none | item/sonar/steering GUI creation; end/load cleanup | near-MAIN isolated client gate |
| Item Finder 3461739344 | Q; Alt distance | GUI.Draw/think | CN-blocked |
| All Jobs See Reports 3169182250 | none | full Override of five Orders | HOLD; order-definition conflict |
| All Jobs See Reports (Lua) 3342076717 | none | OrderPrefab.HasSpecifiedJob single Lua patch | preferred near-MAIN replacement; never co-enable old XML |
| Medical Icons 3748775860 | pause-menu entry/command | item appearance cache + item.created/item.removed + pause UI | current 2.1.1; CN-support/client gate |
| Fabricator Stock Display 3721049839 | none | Fabricator.DrawInputOverLay Prefix + pause menu | **exact shared target with BetterFabricatorUI**; alternative first, combo stress later |
| Storage Icons 2920200449 | none | Inventory.DrawSlot/RemoveItem + storage events | HOLD old API/English config |
| Repair Key 2954442228 | configurable F | think/item.interact | HOLD old/broken/CN |
| Order to Rest 3497161557 | none | restandrecover full Override | HOLD |
| Richer Merchant 2754680120 | none | 5 locationtype full Overrides | HOLD world/economy conflict |
| Quick Swap Hand~Bag 3420322034 | bare LeftAlt | keyUpdate | HOLD hotkey collision |
| Wreck Locator 2767049553 | item tickbox | additive sonar-beacon item | optional content test |
| Ammo Storage 3732248096 | none | 4 vanilla ammo-rack Overrides + additive rack/upgrades | military route structurally/server-cleared; client physical/economy gate only |
| IO Storage 3646358075 | Ctrl+click / Alt interactions | Store/CargoManager, Inventory, Fabricator, Deconstructor, upgrades, cross-sub transfer | HOLD default; major server-profile only |
| Better XP Rates 2652506080 | none | CharacterInfo skill/XP + talent XP settings sync | narrow but hard-coded-English settings; compare XP alternatives |
| JanitorPlus 3622045010 | none | additive mop/decal + root `scr` Override | HOLD low-value/CN/Override |
| XP Catchup 3651612324 | none | additive afflictions/events/talents | optional legacy low-interference catch-up |
| Gain XP for doing your job 3574385658 | none | navterminal/shuttle/event/talent Overrides | HOLD broad progression ownership |
| More XP 2778526865 | none | global SkillSettings Override + C# | HOLD old/global |
| ExtraXP 2962582697 | none | CharacterInfo.GiveExperience Lua patch | HOLD current behavioral/balance reports |
| Level Catchup Crew 3725585101 | none | round/mission/think catch-up logic | preferred CN/current catch-up test; no first-pass stacking with other XP mods |
| Grid Inventory 3786457288 | inventory UI | broad inventory UI reflection/Harmony | HOLD major replacement |
| Advanced Personnal Inventory 3788673654 | R/F + inventory keys | broad Item/Inventory/Character/UI client-server hooks | major-profile only |
| ItemIO BetterMergeStack 3406279065 | none | Fabricator.DrawInputOverLay + ItemContainer merge/GUI | HOLD; **third participant on fabricator overlay target** |
| Extra Info Repair Markers 3755568522 | LeftAlt default, configurable | repair-marker GameScreen/GUI/CharacterHUD draw | near-MAIN isolated; rebind before More Orders combined |
| Duffelbag Locator 3476781710 | none | full Override vanilla duffelbag | optional content override; behind Wreck Locator |
| Unconscious Healthbars 3189828754 | none | think + Character.DrawFront | HOLD legacy/medical HUD overlap |

## Modifier collisions

The use of Alt by multiple mods is mostly contextual, not automatically a collision:
- ConditionBars uses the game's interaction-label state.
- QuickInventoryKeys deliberately reuses that state while clicking inventory.
- More Orders uses LeftAlt while issuing/reprioritizing crew orders.
- Crew Health requires Alt+U.
- Item Finder uses Alt only to show distance while its overlay is active.

The high-confidence patch-target collisions now include:
- QuickInventoryKeys + toomanybaro: both participate in `Inventory.UpdateSlot`.
- BetterFabricatorUI + Fabricator Stock Display: both Prefix `Fabricator.DrawInputOverLay`.
- ItemIO BetterMergeStack also touches `Fabricator.DrawInputOverLay`, creating a three-way fabricator overlay collision family.

The strongest semantic-key collisions are:
- Quick Swap Hand~Bag fires on bare LeftAlt while More Orders uses LeftAlt as its default broadcast modifier.
- Extra Info Repair Markers defaults to LeftAlt too, but unlike Quick Swap its key is configurable, so it stays eligible after rebinding.

## Test ordering

1. Remove GUI Restrictions alone on NEUTRAL V4.
2. QuickInventoryKeys alone on NEUTRAL V4.
3. More Orders alone after its CN/settings surface is closed.
4. toomanybaro alone as legacy-compat test.
5. QuickInventoryKeys + toomanybaro only if both individually pass, with inventory hover/swap/recipe stress.
6. Kubek + More Orders only as a cross-route order/AI integration test; do not ask More Orders to replace Kubek.
7. Ammo Storage uses the existing military profile/evidence; do not duplicate its EA server gate in QOL.
8. IO Storage, Better XP Rates and JanitorPlus do not enter the first combined QOL stack.
9. All Jobs Lua may be isolated with the normal BetterFabricatorUI baseline; old XML All Jobs is forbidden.
10. Fabricator Stock Display must first replace BetterFabricatorUI; only then run the explicit shared-target stress profile.
11. Extra Info Repair Markers alone; if it passes, rebind away from LeftAlt before any More Orders combined test.
12. Level Catchup Crew alone across save/reload/late-join/bot/mission progression; do not stack other XP mods initially.

## Wave6 / successor conflict closure

| Candidate | Input | Main runtime/content target | Cross-QOL disposition |
|---|---|---|---|
| Lootbag 3356750073 | none | 100-slot additive bag | optional content only; large filled inventories carry performance/load risk |
| Hotkey Reload-Swap 2887170458 | R/J/K/L defaults | native client quick reload/loot/stack actions | HOLD until current QuickStackToStorage config-key bug is fixed; overlaps inventory convenience lane |
| Stack Size 62x Lua 2916504564 | none | every loaded `smallitem` ItemPrefab stack limit | HOLD global semantic mutation; never first-pass with 63 Stack |
| 63 Stack / Jenga Champion 3775764508 | item/talent interaction | persistent ExtraStackSize on selected containers | optional balance profile; current/native-CN, isolate from other stack mods |
| ItemIO BetterDeconstructorPush 3522626080 | none | Deconstructor Harmony/reflection | HOLD old ItemIO-family surface |
| Let Me Craft It 3586526700 | read blueprint/datapad | 23 additive content items + five vanilla blueprint Overrides | optional campaign-crafting profile; use CN patch + QYZ 2-key delta |
| More Distinguishable Textures 3539579595 | none | broad copied vanilla item Overrides | HOLD; EA/other item-definition ownership conflict |
| All Crew Suit Up 3768475510 | F6 | Lua crew-suit automation | HOLD superseded; never co-enable with AI Gear Up |
| More hat/helmet slots 3708348126 | none | 24 vanilla wearable Item Overrides | HOLD Enhanced Armaments / EK ownership conflict |
| AI Gear Up 3851478070 | F6; Shift+configured key | native client/server suit/oxygen/fuel orchestration + CharacterInfo save | high-value OPTIONAL; with Kubek, disable `SmarterLoadItems` before runtime |

### AI Gear Up × Kubek gate

Current installed Kubek exposes `SmarterLoadItems` enabled by default with oxygen-tank loading, while AI Gear Up manages oxygen/fuel for assigned suits. The known conflict is configuration/behavior ownership. A current local Kubek source search found no direct `HumanAIController.UnequipUnnecessaryItems` hit, so this is not currently an exact shared-Harmony-target collision.

Do not alter the user's live Kubek configuration while a Barotrauma process is active. Use the dedicated combined test profile and an isolated copied configuration with `SmarterLoadItems` disabled.

## Wave7 current-package conflict closure

| Candidate | Current implementation | Main overlap | Disposition |
|---|---|---|---|
| Press R to Reload 3413495302 | client `Character.ControlLocalPlayer` After patch + bounded retry queue | weapon reload/input only | near-MAIN test; preferred over Hotkey Reload-Swap for reload |
| Immersive Repairs 3114087512 | broad XML Override ownership across repair/power/reactor/turret/container/talent systems | many core/EA/EK/world ownership surfaces | major-profile only; not default QOL |
| Multiplayer crew manager REVIVED 3584105566 | server C# character persistence/control + sidecar character data | campaign save/respawn/control semantics | HOLD default; MP major-profile only |
| Display Ruin Map 3426396486 | full Override of `handheldstatusmonitor` | one common vanilla item | optional; no exact current V4 package hit found, but ownership gate remains |
| AutoRecycleLoot 3819670743 | server `character.death` + `roundStart`, additive recycler container | loot/resource economy; Kubek also listens to character.death | optional; Kubek death hook only clears its own cache; no exact item-move collision found |
| Oxygen Reloader 2958095512 | client manual tank swap | default Q key + suit/oxygen convenience | optional low-priority; rebind if Item Finder is used |

### AutoRecycleLoot × Barotraumatic current recheck

A November Workshop comment reported an older Fractal Pylon interaction where an invisible electrical item was recycled into the submarine. Current actual source no longer follows that path:
- current AutoRecycle 1.0.6 snapshots only `character.Inventory.AllItemsMod` on `character.death`;
- current Barotraumatic FractalPylon inventory contains only fulgurium, thorium and alienpowercell;
- `pylonexplosivethunder` and `pylonelectropulse` are spawned with `spawnposition="This"` as world items, not into the corpse inventory;
- the current recycler also excludes locked/non-player-team items and configured weapon tags during candidate transfer.

Therefore the old report is retained as historical regression context, not treated as a current static blocker. A real FractalPylon mission regression is still required before MAIN/default promotion.

### Press R compatibility scope

The current 1.0.26 package is client-only and zero-Override. It is the preferred reload-only candidate for the Enhanced Armaments baseline. Combat Overhaul Legacy / Guns Enhanced style weapon systems must use their specific compatibility route instead of assuming this generic profile.

## Wave8 current-package closure

| Candidate | Actual implementation | Current ecosystem implication | Disposition |
|---|---|---|---|
| No Role Balance v2 2848335074 | full Override of all six vanilla Job definitions | copies skill/itemset/AI-objective surfaces and fights job/AI ownership | HOLD |
| Simple Scannable Plants 3701257910 | two additive EventSets; zero code/Override | adds/removes `ore` tag on wild plants for mineral scanner visibility | near-MAIN optional; low interference |
| Diving Suit Light 3297568863 | one wrapper containing full copied diving-suit Item definitions | exact `combatdivingsuit` ownership overlap with Enhanced Armaments | HOLD |
| Enhanced Medical Operation 3258325564 | 240 files; 59 definitions; 575 Override children | complete medical/armor/health overhaul | major medical profile only; English-only current payload |
| 12 Slots++ 2989335840 | replaces vanilla fabricator/deconstructor/medical machine definitions | stale full-layout ownership against BetterFabricatorUI/current UI lane | HOLD |
| Press R GE Patch 3457759775 | single Lua patch `Character.Control` | only meaningful with Guns Enhanced 3371925534 | profile support only |
| Neurotrauma In-Game Guide 3689560523 | Lua guide/chat/pause UI over NT pages | NTCS-only; Chinese pages lag English by 206 unique keys | OPTIONAL_WITH_NTCS_CN_PARTIAL |

### Simple Scannable Plants mechanism

The live payload has only `filelist.xml` and `MakeScannableEvent.xml`. It does not override plant items. At level start it tags attached items with `plant` as `ore`; a periodic 10-second event removes `ore` after the plant is detached. This preserves current/modded plant definitions and is structurally preferable to the older Lua scanner route.

### Neurotrauma Guide localization boundary

Current unique leaf-key parity from the live package:
- English: 1896
- Simplified Chinese: 1740
- missing from Chinese: 206
- extra/stale Chinese-only keys: 50

The base NTCS route remains separately closed at 819/819 by its existing QYZ support. The Guide's partial translation is an add-on limitation and must not downgrade the accepted NTCS root evidence.

## Wave9 targeted successor closure

| Candidate | Exact current surface | Current collection implication | Disposition |
|---|---|---|---|
| Missing No 3716489248 | legacy client DLL has stale `IAssemblyPlugin` identity; current-client companion targets `GameClient.ReportError` + `ClientEntityEventManager.Read`; server `GameServer.HandleClientError`; only error values 0/1 selected | narrow fail-soft; server/round PASS; current-client Harmony harness PASS; in-game LuaCs/warning reproduction pending | OPTIONAL_TEST_STABILITY_CN_CLIENT_HARNESS_PASS_INGAME_PENDING |
| Hide Your Items / Cloaker 3573721556 | one XML Cloaker item + transparency UI | current installed Workshop XML scan found 0 Cloaker occurrences | low-priority cosmetic OPTIONAL, native CN |
| Soundproof Walls 3153737715 | 49 files / 6 DLLs, full audio/effects subsystem | major audio ownership, not low-interference QOL | separate audio-major profile |
| Enhanced Immersion Zoom 3123289876 | one client Lua camera patch | camera-state/resolution ownership | default HOLD |
| Better Charging 3349452723 | owns battery/chargingdock/oxygen-shelf definitions | gameplay/power balance ownership | non-default gameplay OPTIONAL |
| Traumatic Presence 3393519245 | 7 DLL external-presence stack | no core campaign-control value | default HOLD |
| Sandbox Menu 3127723131 | 6 Lua hooks + admin/debug UI | privileged GM/debug surface | default HOLD |
| In Game Character Customizer 3726361404 | `TabMenu.CreateCrewListFrame` + `GameScreen.AddToGUIUpdateList`; current 1.15.34.1 client/server C# | major cosmetic/permission workflow; 17 UI literals covered by a four-method client CN companion; default CurrentCrew, AnyCrew requires ManagePermissions | OPTIONAL_MAJOR_COSMETIC_PROFILE_CN_PATCH_HARNESS_PASS_CLIENT_GATE |

## Character Customizer CN compatibility surface

| Layer | Exact ownership | Cross-route effect | Gate |
|---|---|---|---|
| Original client plugin | `TabMenu.CreateCrewListFrame`, `GameScreen.AddToGUIUpdateList` | adds a crew-row button and updates its open customization UI; no content Override ownership | include in the expanded source patch graph |
| CN companion | `AddCustomizeButtonToRow`, `OpenCustomizationWindow`, `EnsureCustomColorButtons`, `SimpleColorPicker..ctor` | four client-only transpilers; does not overlap the original two targets; 17/17 source literals mapped | fixture Harmony harness 4/4; in-game client UI pending |
| Original server plugin | `Apply` / `Sync` / permission-request network messages; permission commands | server-side campaign appearance persistence and permission XML; default CurrentCrew, AnyCrew gated by ManagePermissions | Dedicated Server profile gate pending |

Server-side validation checks alive sender/target, crew membership, sanitized/valid names, allowed head tags, known personality traits and clamped attachment indices. It writes permission policy to `Data/InGameCharacterCustomizerPermissions.xml`; this is a deliberate server setting, not a save-content Override.

The original package is current 1.15.34.1, 10 files, no content definitions/Overrides. The CN companion is Client-only and loaded after the root. Keep the whole feature in its isolated optional cosmetic profile: it requires C# mod loading on both sides and is not essential campaign QOL.

## Wave10 stability/network closure

| Candidate | Exact current target | Interaction with current stack | Disposition |
|---|---|---|---|
| Dont Open Debug Console On Errors 2807566753 | `DebugConsole.ThrowError` Before+After only | presentation-only; no exception suppression; no custom text | near-MAIN client-only test |
| Don't Crash 3462357985 | finalizers on `GameMain.Update`, `GameMain.Draw`, `GameServer.Update`; GUI/console helper patches | broad lifecycle exception suppression obscures root-cause/freeze attribution | **HOLD** |
| NetworkTweaks 3329396988 | global `NetConfig` + `MinimumMidRoundSyncTimeout` assignments | policy overlap with ReboundGuard/performance lane | **HOLD** |
| Disconnect Kill And Stun Remover 2658872348 | `Game.DisableDisconnectCharacter(true)` | changes multiplayer disconnect gameplay semantics | explicit MP OPTIONAL |

No Wave10 root enters the recommended staging profile before Windows client acceptance. `Don't Crash` and `NetworkTweaks` are forbidden from active QOL profiles by the route validator.


## Current 3.5.5 patch-graph closure

Authoritative graph: Actions **47986240136**, current Kubek 3.5.5.

| Shared surface | Roots | Disposition |
|---|---|---|
| `GameMain::Update` | Enhanced Loading + Performance & Anti-Rubberband | performance-route shared lifecycle; already covered by dedicated lifecycle hardening |
| `GameScreen::Draw` | Shadow Culling + Performance & Anti-Rubberband | client render stress required; do not attribute a freeze from static overlap alone |
| `GameSession::EndRound` | Remove GUI Restrictions + Performance & Anti-Rubberband | **QOL promotion blocker** until Windows end-round/load/restart stress |
| Lua `item.removed` | Medical Icons + Kubek 3.5.5 | event coexistence, not exact method collision; client stress item |
| Lua `stop` | Medical Icons + Kubek 3.5.5 | shutdown/unload coexistence stress |
| Lua `think` | Press R + Kubek 3.5.5 | per-frame/event cadence stress; hotkey/AI client gate |

The graph found **209 unique parsed method targets** across 16 roots but only **3 exact cross-root method overlaps**, so broad “many mods patch the same things” claims are not supported. The narrow overlaps above are the current evidence-backed stress targets.

## Missing No Chinese warning compatibility surface

| Root / companion | Exact target | Side | Interaction | Current disposition |
|---|---|---|---|---|
| Missing No 3716489248 | `GameClient.ReportError`, `ClientEntityEventManager.Read`, `GameServer.HandleClientError` | client + server | narrow ClientNetError 0/1 fail-soft | isolated stability candidate; server round-start PASS |
| QYZ Missing Entity Guard CN Compat | legacy path: `MissingEntityGuard.Client.Plugin.ShowWarning`; current path: `Barotrauma.Networking.GameClient.ReportError` + `ClientEntityEventManager.Read` | client only | mutually exclusive legacy-localization or current-client fail-soft replacement | current-client compile + Harmony harness PASS; in-game LuaCs runtime pending |

The companion is ordered below the Workshop root and has two mutually exclusive paths:
- legacy DLL loadable: patch only `ShowWarning` literals, leaving the original network fail-soft patches in charge;
- current 1.15.34.1 client: reimplement the original client fail-soft prefix/transpiler on `GameClient.ReportError` and `ClientEntityEventManager.Read`, because the old client DLL has a stale `IAssemblyPlugin` assembly identity.

The current-client fallback does not touch the original server method, add content definitions/Overrides, or write save data. The legacy warning transpiler verifies all nine expected literals before replacing any of them; if the upstream DLL changes, it leaves the method unchanged rather than applying a partial translation. The local companion is tracked separately from the 16-root/209-method Workshop patch graph until in-game Windows acceptance is complete.

Do not add this package to Neutral recommended staging. It belongs only to `QYZ_TEST_MISSING_NO_QOL_V1.xml`.

The original client DLL has a stale `IAssemblyPlugin` assembly identity (it expects the interface in `Barotrauma.dll`; current 1.15.34.1 exposes it in the LuaCs client assembly). The companion detects whether the legacy plugin type is loadable: it localizes only the legacy warning when available, otherwise it supplies the current-client implementation. This avoids duplicate ownership of `ReportError` and `Read` on either path. The local Harmony harness confirmed the current path registered one prefix and one transpiler, matched the Read IL sequence, and removed both patches on Dispose.
