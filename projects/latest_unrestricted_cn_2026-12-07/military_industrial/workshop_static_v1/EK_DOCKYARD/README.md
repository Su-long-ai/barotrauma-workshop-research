# EK Dockyard Remastered source audit

- Source: Steam Workshop / local package
- Workshop: 3012187347
- Package modversion: 1.0.28
- Package gameversion: 1.15.34.1
- Registered files: 34; XML: 34; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 343; unique identifiers: 343; duplicates: 0
- Weapon-like: 19; ammo-like: 49; armor/suit-like: 6
- Fabricate recipe edges: 82; deconstruct edges: 71; store rows: 154 across 6 named stores
- Items with fabrication: 27; deconstruction: 27; repairable: 104; upgrades: 2
- Override blocks: 5; direct override target rows: 13
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 3; languages: {'Traditional Chinese': 1, 'Simplified Chinese': 1, 'English': 1}
- Traditional Chinese direct current-item coverage: names 332/343, descriptions 314/343, both 314/343
- Simplified Chinese direct current-item coverage: names 332/343, descriptions 314/343, both 314/343
- English direct current-item coverage: names 324/343, descriptions 324/343, both 324/343

## Category counts
- Electrical: 77
- Decorative: 63
- Alien: 40
- Machine: 40
- Misc: 18
- Legacy: 9
- Fuel: 6
- Diving: 1
- Medical: 1
- Weapon: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
