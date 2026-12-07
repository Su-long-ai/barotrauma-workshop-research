# Anomalous Artefacts source audit

- Source: Steam Workshop current payload 3169653196
- Workshop: 3169653196
- Package modversion: 1.0.53
- Package gameversion: 1.13.5.0
- Registered files: 27; XML: 27; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 235; unique identifiers: 235; duplicates: 0
- Weapon-like: 58; ammo-like: 12; armor/suit-like: 4
- Fabricate recipe edges: 174; deconstruct edges: 676; store rows: 561 across 8 named stores
- Items with fabrication: 50; deconstruction: 127; repairable: 2; upgrades: 9
- Override blocks: 1; direct override target rows: 10
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 2; languages: {'English': 2}
- English direct current-item coverage: names 196/235, descriptions 195/235, both 195/235

## Category counts
- Alien: 82
- Weapon: 47
- Misc: 39
- Equipment: 18
- Material: 17
- Medical: 14
- Decorative: 6
- Electrical: 5
- Machine: 2
- Diving: 2

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
