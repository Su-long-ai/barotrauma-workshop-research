# Combat Overhaul Legacy source audit

- Source: Steam Workshop / local package
- Workshop: 3028141718
- Package modversion: 1.2
- Package gameversion: 1.15.34.1
- Registered files: 63; XML: 62; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 696; unique identifiers: 696; duplicates: 0
- Weapon-like: 173; ammo-like: 188; armor/suit-like: 81
- Fabricate recipe edges: 1295; deconstruct edges: 854; store rows: 2153 across 7 named stores
- Items with fabrication: 518; deconstruction: 612; repairable: 2; upgrades: 431
- Override blocks: 19; direct override target rows: 198
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 4; languages: {'English': 2, 'Russian': 2}
- English direct current-item coverage: names 483/696, descriptions 457/696, both 457/696
- Russian direct current-item coverage: names 484/696, descriptions 473/696, both 473/696

## Category counts
- weapon: 320
- Equipment: 107
- Weapon: 77
- Diving: 28
- Material: 21
- Misc: 13
- Decorative: 3
- Machine: 2
- hidden: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
