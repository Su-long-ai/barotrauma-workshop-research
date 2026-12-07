# Ssparky's Gunnery source audit

- Source: Steam Workshop current payload 2895083880
- Workshop: 2895083880
- Package modversion: 1.7.5
- Package gameversion: 1.13.4.0
- Registered files: 17; XML: 17; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 119; unique identifiers: 119; duplicates: 0
- Weapon-like: 89; ammo-like: 72; armor/suit-like: 0
- Fabricate recipe edges: 235; deconstruct edges: 66; store rows: 237 across 6 named stores
- Items with fabrication: 39; deconstruction: 39; repairable: 17; upgrades: 25
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 3; languages: {'English': 1, 'Russian': 1, 'Simplified Chinese': 1}
- English direct current-item coverage: names 88/119, descriptions 88/119, both 88/119
- Russian direct current-item coverage: names 89/119, descriptions 89/119, both 89/119
- Simplified Chinese direct current-item coverage: names 89/119, descriptions 89/119, both 89/119

## Category counts
- Weapon: 89
- Misc: 29
- Wrecked: 19
- Machine: 17
- Material: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
