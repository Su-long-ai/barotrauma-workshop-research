# QYZ Fleet MAIN CN Runtime 1.0

Target: the current `final_complete` FLEET MAIN selection on Barotrauma 1.15.34.1.

This narrow LuaCs support layer translates the remaining high-confidence player-visible `ItemLabel.Text` literals found by the fresh all-field selected-vessel audit for exactly four current MAIN vessels:

- 双鱼座~Pisces: 4 literals.
- 【TSM】重型火力支援舰 '关外': 3 literals.
- Humpback Großreinigung: 18 literals.
- Typhoon-Is-C -100th-: 15 literals.

Total mapped literals: 40.

The package does not alter weapons, hulls, wiring, reactor logic, AI, balance, items, recipes or submarine files. It patches exact label text only on the four exact selected submarine names, at item creation and round start. Two long Humpback description strings are matched by narrow exact-submarine prefixes because the fresh evidence report truncates those values; all other mappings are exact-string replacements.

This is deliberately narrower than translating every submarine variant in the corresponding Workshop packages. The global FLEET route only needs the selected MAIN vessels closed; other variants remain independently reviewable.

Source evidence: Fleet MAIN selected-vessel gate run 47896430859 plus the current `final_complete` route output.
