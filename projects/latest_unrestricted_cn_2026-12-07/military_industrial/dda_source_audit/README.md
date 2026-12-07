# Deep Diving Armory source audit

- Source: Steam Workshop / local package
- Workshop: 3159849099
- Package modversion: 0.5.197
- Package gameversion: 1.15.33.2
- Registered files: 357; XML: 334; missing: 0; case mismatches: 4; parse errors: 0
- Top-level item prefabs: 1296; unique identifiers: 1296; duplicates: 0
- Weapon-like: 945; ammo-like: 493; armor/suit-like: 167
- Fabricate recipe edges: 1921; deconstruct edges: 634; store rows: 1547 across 8 named stores
- Items with fabrication: 708; deconstruction: 719; repairable: 3; upgrades: 399
- Override blocks: 5; direct override target rows: 278
- C# source files: 67; Lua files: 239; DLL files: 42
- Localization files: 6; languages: {'Simplified Chinese': 3, 'English': 3}
- Simplified Chinese direct current-item coverage: names 1151/1296, descriptions 976/1296, both 971/1296
- English direct current-item coverage: names 1147/1296, descriptions 967/1296, both 967/1296

## Category counts
- Weapon: 928
- Equipment: 246
- Electrical: 56
- Material: 39
- Medical: 14
- Machine: 8
- weapon: 5
- Diving: 5
- Misc: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
