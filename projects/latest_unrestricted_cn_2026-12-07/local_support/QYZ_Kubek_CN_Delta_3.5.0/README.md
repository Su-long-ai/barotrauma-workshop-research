# QYZ Kubek AI CN Delta 3.5.0

Target:
- Kubek's Advanced AI / Advanced AI - Smarter Bots 3.5.0
- Barotrauma 1.15.34.1
- upstream Chinese patch 3831027736

Why this exists:
- current Kubek root has 298 English localization keys;
- the old upstream Chinese patch still covers 140 current keys;
- 158 current keys were added/changed after that patch;
- this delta translates only those 158 missing keys.

The delta is split by feature:
- GUI settings
- combat
- crew radio
- mining crew
- Ore Run
- prosthetic fitting
- miscellaneous notices
- guide
- C#/host guidance
- orders

It deliberately does not replace the upstream 140 translations.

Validation requirements:
- 298/298 current root localization keys covered by upstream CN + QYZ delta;
- zero overlap between QYZ delta and upstream current keys;
- zero delta keys absent from the current root;
- placeholders such as [name], [count], [item], [side] must match the English source exactly;
- dependencies must point to current Kubek root and upstream CN with order=Below.

This closes localization XML only. Hard-coded user-facing C#/Lua strings are audited separately before calling the whole mod fully Chinese.
