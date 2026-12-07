# QOL wave 3 deep audit V1

Evidence:
- live Workshop package audit: **47894414016 — PASS**
- deep DLL/XML audit: **47895707658 — PASS**
- target game: Barotrauma 1.15.34.1

## 3732248096 — Ammo Storage

Live payload:
- 1.10.6 / game 1.15.34.1
- XML-only; native Simplified Chinese
- additive ammo-storage items/upgrades
- root Override replaces four live vanilla identifiers:
  - railgunshellrack
  - coilgunammoshelf
  - railgunshellrackwrecked
  - coilgunammoshelfwrecked

Do not duplicate the military route's already-stronger evidence:
- `agent/military-industrial-2026-12-08` pair audit reports **0 exact Item-ID overlap** and **0 exact Override-target overlap** against Enhanced Armaments.
- its EA+Ammo Storage 1.15.34.1 Dedicated Server run starts successfully with **0 material errors**.
- the global compatibility matrix already carries Ammo Storage in the military combined candidate and leaves physical rack fit, visuals/economy and long-campaign behavior as client/editor gates.

QOL disposition: **OPTIONAL_TEST_ARSENAL_CLIENT_GATE**. Inherit military server/static evidence rather than rerunning it.

## 3646358075 — IO Storage

Live payload:
- 2.1.2 / game 1.15.34.1
- native Simplified Chinese
- 9 plugin DLLs plus item/data-card XML; no concrete XML Override found

Decompiled scope is broad rather than "small inventory UI":
- Store / owned-items / sell-list paths
- CargoManager
- Inventory / CharacterInventory / Item
- ItemContainer
- Fabricator ingredient/limit/input/output/start/draw paths
- Deconstructor process/output paths
- UpgradeStore / UpgradeResourceCost
- CampaignMode item transfer between submarines
- mission/data-card/network/terminal virtualization support

The live Workshop documentation requires Lua Linker (But C#) support and treats ordinary single-player as unsupported (author comments indicate it may work, but is not supported). The author also warns conversion under server lag can rarely lose items.

QOL disposition: **HOLD_DEFAULT_OPTIONAL_MAJOR_SERVER_PROFILE**. It is valuable enough to retain as a future isolated create-server/major-storage profile, but it is not low-interference and does not belong in the default single-player-oriented QOL stack.

## 2652506080 — Better XP Rates

Live payload:
- 1.3.0 / game 1.15.34.1
- PluginInfo + client/server DLLs; no content definitions/Overrides

Decompiled behavior is narrow:
- CharacterInfo.IncreaseSkillLevel prefix
- CharacterInfo.GiveExperience prefix
- talent XP ability ApplyEffect prefix/finalizer
- settings synchronization/menu integration
- 0–10 skill/talent XP multiplier range, default 1.0

Chinese gate:
- setting group, labels, tooltips and multiplayer explanatory text are hard-coded English in the DLL.
- vanilla skill names can reuse game localization, but the mod's own configuration surface cannot be closed by a simple XML text pack.

QOL disposition: **OPTIONAL_TEST_CN_BLOCKED**. Before maintaining a code fork, compare current 1,488-root XP alternatives.

## 3622045010 — JanitorPlus

Live payload:
- 1.0.14 / game 1.15.34.1
- XML-only
- English/Russian text, no Simplified Chinese
- adds mop/decal content
- `scr.xml` is a root `<Override>` for identifier `scr`

QOL disposition: **HOLD_DEFAULT_LOW_VALUE_CN_OVERRIDE**. Current-version compatibility is good, but the value is too small to justify an extra Override plus untranslated visible content in the Chinese-first default.

## Cross-route conclusion

Wave3 does not add a new default MAIN item:
- Ammo Storage is already better owned and tested by the military route.
- IO Storage is a major system profile, not low-interference QOL.
- Better XP Rates is structurally clean but loses to the Chinese-first gate.
- JanitorPlus loses on value/CN/Override tradeoff.

This is intentional: high global value wins over local novelty.
