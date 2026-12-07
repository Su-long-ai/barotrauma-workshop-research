# EK Mods - Definitive Edition source audit

- Source: Steam Workshop / local package
- Workshop: 3454053631
- Package modversion: 2.6.8
- Package gameversion: 1.15.34.1
- Registered files: 66; XML: 65; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 1058; unique identifiers: 1058; duplicates: 0
- Weapon-like: 327; ammo-like: 289; armor/suit-like: 33
- Fabricate recipe edges: 1030; deconstruct edges: 1243; store rows: 2147 across 11 named stores
- Items with fabrication: 397; deconstruction: 516; repairable: 155; upgrades: 14
- Override blocks: 20; direct override target rows: 24
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 6; languages: {'English': 5, 'Russian': 1}
- English direct current-item coverage: names 1005/1058, descriptions 1004/1058, both 1004/1058
- Russian direct current-item coverage: names 920/1058, descriptions 918/1058, both 918/1058

## Category counts
- Weapon: 289
- Misc: 219
- Machine: 127
- Legacy: 95
- Electrical: 81
- Equipment: 67
- Decorative: 49
- Alien: 42
- Diving: 19
- Medical: 12
- Material: 6
- Fuel: 5
- misc: 2
- hidden: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
