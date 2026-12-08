# Optional wreck shortlist V2

Target: Barotrauma 1.15.34.1  
Baseline: World MAIN V6 (New Wrecks content-only, no M&S)

This is the current evidence-based ranking of the additive wreck families after New Wrecks became MAIN.

## 1. SOFA'S WRECKS — OPTIONAL_WRECK_STATIONS

Workshop: 2497415213

Closed:
- 20 station/beacon-style wrecks;
- zero internal-name overlap with New Wrecks;
- zero Override nodes;
- zero Lua/C#/DLL;
- no material player-visible prose/ItemLabel English found by the global scanner; remaining scanner hits are technical submarine names;
- 8/8 current real rounds;
- natural SOFA wreck generation observed;
- dependency errors: 0;
- severe errors: 0.

This is the strongest additive wreck option because it expands the **type** of wreck content rather than mostly adding another set of ordinary submarine wrecks.

Profile:
- `QYZ_WORLD_SOFA_OPTIONAL_V1.xml`

## 2. [BOS]Wrecks — OPTIONAL_WRECKS_ORDERED

Workshop: 2776997644

Closed runtime evidence:
- 15 wreck entries, 13 unique against New Wrecks;
- no runtime code / zero Override nodes;
- built-in Simplified Chinese support;
- 8/8 current real rounds;
- natural unique BOS generation observed: `Herja_Wrecked`, `Typhon2_Wrecked`, `Orca2_Wrecked`;
- dependency errors: 0;
- severe errors: 0.

Material caveat:
- `Berilia_Wrecked2` and `Winterhalter_Wrecked` collide by internal name with New Wrecks;
- both pairs are raw-different and normalized-semantic-different, so this is real shadow risk rather than duplicate content.

Policy:
- use `QYZ_WORLD_BOS_OPTIONAL_V1.xml`;
- keep New Wrecks above BOS;
- SOFA remains the preferred first additive wreck extension because it has zero name overlap and adds a more distinct station/beacon wreck category.

## 3. Ssparky's Reduxed Wreck Collection — LOCALIZATION_GATED_SECONDARY

Workshop: 3050033928

Static:
- 16 wrecks;
- zero internal-name overlap with New Wrecks;
- zero Override/code surface.

Chinese blocker:
- 11/16 wreck files contain non-empty English `Submarine.description` values;
- no English ItemLabel surface found in the current static extraction.

This is technically easy to close with native `Submarine.Description.<internal name>` localization keys, but it should only receive that support after BOS/SOFA incremental value is settled. Avoid adding wreck density merely because the definitions are collision-free.

## 4. Astra's Wrecks — LOW_PRIORITY_LOCALIZATION_GATED

Workshop: 2552778989

Static:
- 7 wrecks;
- zero internal-name overlap with New Wrecks;
- zero Override/code surface.

Chinese blocker:
- 7/7 wrecks have English `Submarine.description`;
- no English ItemLabel surface in the current static extraction.

It adds the fewest wrecks of the four and requires localization work for every wreck. Keep as a later variety-lab candidate rather than spending runtime budget before higher-value routes close.

## Selection policy

Do not stack all four by default. Ranking is based on global value:
1. distinct content type / quality;
2. real current-version generation;
3. collision surface;
4. localization completeness;
5. added pool density.

A small regression is not an automatic rejection, but an additive family must justify its extra density and support cost.
