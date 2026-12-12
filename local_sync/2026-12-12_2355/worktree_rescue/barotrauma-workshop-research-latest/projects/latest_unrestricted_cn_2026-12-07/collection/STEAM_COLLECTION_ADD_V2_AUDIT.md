# Steam collection add audit V2 — 2026-12-08

- Collection: **QYZ Barotrauma 中文战役合集 V1.1**
- Workshop ID: `3852311895`
- App ID: `602960`
- Visibility before and after: **Private**
- Target manifest: `release/steam-ready-v1/collection/WORKSHOP_IDS_V2.txt`
- Manifest source commit: `ffee9bc16cfc3f9d6f4fd01ed5d911a1f3d83b36`
- Target manifest: 154 unique Workshop IDs; validated 154/154 before this add operation.

## Live readback and add result

| Check | Result |
|---|---:|
| Existing collection children before | 28 |
| Target manifest IDs already present | 16 |
| New items required | 138 |
| Successfully added | 138 |
| Failed / unresolved | 0 |
| Existing non-manifest support items retained | 12 |
| Final collection children | **166** |
| Target manifest IDs present after | **154/154** |
| Visibility after | **Private** |

## Method and boundary

Used Steamworks `Ugc.Item.AddDependency()` against the existing collection item, which adds children to a collection directly. The process did **not** call `Ugc.Editor.SubmitAsync()`, publish the collection, alter visibility, edit its description, delete children, or create a replacement collection.

Final Steamworks readback confirmed:
- Collection ID `3852311895`
- Visibility `Private`
- 166 children
- All 138 previously missing manifest IDs present
- Zero remaining manifest IDs

Detailed machine-readable results: `STEAM_COLLECTION_ADD_V2_AUDIT.json`.
