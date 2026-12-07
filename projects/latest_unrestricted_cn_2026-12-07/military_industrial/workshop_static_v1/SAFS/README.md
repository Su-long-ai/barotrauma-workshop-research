# S.A.F.S source audit

- Source: Steam Workshop / local package
- Workshop: 3341377109
- Package modversion: 1.0.61
- Package gameversion: 1.13.4.0
- Registered files: 35; XML: 35; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 51; unique identifiers: 51; duplicates: 0
- Weapon-like: 24; ammo-like: 10; armor/suit-like: 2
- Fabricate recipe edges: 160; deconstruct edges: 193; store rows: 170 across 7 named stores
- Items with fabrication: 32; deconstruction: 33; repairable: 11; upgrades: 6
- Override blocks: 1; direct override target rows: 1
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 13; languages: {'English': 1, 'French': 1, 'German': 1, 'Polish': 1, 'Turkish': 1, 'Brazilian Portuguese': 1, 'Latinamerican Spanish': 1, 'Castilian Spanish': 1, 'Japanese': 1, 'Korean': 1, 'Simplified Chinese': 1, 'Traditional Chinese': 1, 'Russian': 1}
- English direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- French direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- German direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Polish direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Turkish direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Brazilian Portuguese direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Latinamerican Spanish direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Castilian Spanish direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Japanese direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Korean direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Simplified Chinese direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Traditional Chinese direct current-item coverage: names 33/51, descriptions 22/51, both 22/51
- Russian direct current-item coverage: names 33/51, descriptions 22/51, both 22/51

## Category counts
- Equipment: 22
- Weapon: 22
- Diving: 11
- mediumitem: 2
- Misc: 1
- Eguipment: 1
- smallitem: 1
- weapon: 1
- gunsmith: 1
- mountableweapon: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
