# Deep Diving Armory source audit

- Source: Steam Workshop / local package
- Workshop: 3159849099
- Package modversion: 0.5.205
- Package gameversion: 1.15.34.1
- Registered files: 327; XML: 303; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 1198; unique identifiers: 1198; duplicates: 0
- Weapon-like: 879; ammo-like: 472; armor/suit-like: 141
- Fabricate recipe edges: 1681; deconstruct edges: 554; store rows: 1392 across 8 named stores
- Items with fabrication: 620; deconstruction: 631; repairable: 3; upgrades: 366
- Override blocks: 5; direct override target rows: 278
- C# source files: 0; Lua files: 147; DLL files: 6
- Localization files: 6; languages: {'Simplified Chinese': 3, 'English': 3}
- Simplified Chinese direct current-item coverage: names 1062/1198, descriptions 885/1198, both 882/1198
- English direct current-item coverage: names 1056/1198, descriptions 876/1198, both 876/1198

## Category counts
- Weapon: 863
- Equipment: 216
- Electrical: 56
- Material: 39
- Medical: 14
- Machine: 8
- weapon: 4
- Diving: 2
- Misc: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
