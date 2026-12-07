# Deep Diving Armory namespace / override risk audit V1

Source revision: `b1b0f9eddc373d03e2521b8e820e1e15c9bb893a`

## Item namespace

The corrected source catalog contains 1,296 unique top-level item identifiers.

- 973 identifiers (**75.1%**) use the `deep_` prefix.
- 323 identifiers (**24.9%**) do not.
- The non-`deep_` set is not automatically a collision, but it is the mandatory cross-mod comparison surface.
- High-priority generic-looking examples include `saltpeter_powder`, `sulfur_powder`, `gun_powder`, `gun_powder_fulgurium`, `glassfibre`, `engineeringplastic`, `groundglass`, `KEVLAR`, `saltpeter_mineral`, `sulfur_mineral`, `gold_mineral`, and `ore_refining_machine`.
- Large caliber families such as `556x45round*`, `545x39round*`, `762x39round*`, `762x51round*`, etc. are also unprefixed. These are less generic than the material names but still cannot be assumed safe against another armory.

## Override surface

DDA currently has five top-level `<Override>` blocks. They are broad package-level overrides rather than duplicate Item prefabs:

1. `Afflictions/afflictions.xml` — installs DDA gunshot / shrapnel / calm / injury affliction definitions.
2. `NPC/Jobs.xml` — replaces vanilla job definitions, including starting/PvE/PvP gear with DDA firearms and ammunition.
3. `map/LocationTypes.xml` — adds DDA location types and also replaces the vanilla `None` location type to add transitions into DDA mobile-city / combat-outpost locations.
4. `map/OutpostWallChange.xml` — replaces multiple biome outpost level-generation presets.
5. `UI/style.xml` — replaces `MainMenuVignette`; mostly cosmetic.

## Consequence

DDA must be treated as a **combat/world integration overhaul**, not as a drop-in additive weapon pack. Even if pairwise Item-ID overlap with Enhanced Armaments is low, the job/map overrides can collide with T.S.M, world-generation mods, job overhauls, NPC-equipment mods and other packages that override the same vanilla roots.

Promotion rule:
- DDA remains `OPTIONAL_ISOLATED`.
- Pairwise item-ID comparison is necessary but not sufficient.
- A MAIN-stack proposal requires explicit merge/compatibility treatment for Jobs + LocationTypes + outpost level generation, and a runtime campaign smoke with the actual world/mission stack.
