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

The strongest new semantic-key collision is Quick Swap Hand~Bag firing on bare LeftAlt while More Orders uses LeftAlt as its default broadcast modifier.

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
