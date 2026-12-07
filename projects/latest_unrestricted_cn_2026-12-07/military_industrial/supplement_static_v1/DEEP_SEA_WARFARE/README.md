# Deep sea Warfare source audit

- Source: Steam Workshop current payload 3147664299
- Workshop: 3147664299
- Package modversion: 1.1.39
- Package gameversion: 1.15.34.1
- Registered files: 20; XML: 20; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 445; unique identifiers: 445; duplicates: 0
- Weapon-like: 277; ammo-like: 198; armor/suit-like: 9
- Fabricate recipe edges: 1226; deconstruct edges: 439; store rows: 1518 across 10 named stores
- Items with fabrication: 257; deconstruction: 266; repairable: 0; upgrades: 7
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 0; languages: {}

## Category counts
- Weapon: 268
- weapon: 53
- Equipment: 35
- Misc: 12
- Medical: 9
- Diving: 3
- Machine: 2
- Material: 1
- material: 1
- Electrical: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
