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

The actual high-confidence collision in this wave is **patch-target**, not merely key choice: QuickInventoryKeys and toomanybaro both participate in Inventory.UpdateSlot.

## Test ordering

1. Remove GUI Restrictions alone on NEUTRAL V4.
2. QuickInventoryKeys alone on NEUTRAL V4.
3. More Orders alone after its CN/settings surface is closed.
4. toomanybaro alone as legacy-compat test.
5. QuickInventoryKeys + toomanybaro only if both individually pass, with inventory hover/swap/recipe stress.
6. Kubek + More Orders only as a cross-route order/AI integration test; do not ask More Orders to replace Kubek.
7. Ammo Storage uses the existing military profile/evidence; do not duplicate its EA server gate in QOL.
8. IO Storage, Better XP Rates and JanitorPlus do not enter the first combined QOL stack.
