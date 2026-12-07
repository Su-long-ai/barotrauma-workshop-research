# LeCrazyy's Item Variety Pack source audit

- Source: Steam Workshop current payload 3102890068
- Workshop: 3102890068
- Package modversion: 0.59
- Package gameversion: 1.15.33.2
- Registered files: 17; XML: 17; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 229; unique identifiers: 229; duplicates: 0
- Weapon-like: 132; ammo-like: 59; armor/suit-like: 5
- Fabricate recipe edges: 249; deconstruct edges: 202; store rows: 425 across 10 named stores
- Items with fabrication: 102; deconstruction: 111; repairable: 5; upgrades: 87
- Override blocks: 3; direct override target rows: 20
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 3; languages: {'English': 1, 'Russian': 1, 'Brazilian Portuguese': 1}
- English direct current-item coverage: names 160/229, descriptions 145/229, both 145/229
- Russian direct current-item coverage: names 98/229, descriptions 88/229, both 88/229
- Brazilian Portuguese direct current-item coverage: names 104/229, descriptions 93/229, both 93/229

## Category counts
- Weapon: 123
- Equipment: 36
- Machine: 10
- Alien: 7
- Misc: 6
- Diving: 5
- Electrical: 4
- Medical: 2
- Material: 2
- Weapons: 1
- Decorative: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
