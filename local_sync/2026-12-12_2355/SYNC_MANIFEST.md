# Local sync checkpoint — 2026-12-12 23:55 +08

Purpose: emergency local-to-GitHub checkpoint before workstation goes offline.

Included:
- QuickBuyAll current top-level source, project files, local acceptance results and runtime state snapshots.
- Published QYZ Quick Buy All Workshop package 3854340017, version 1.9.4 (Loader + Runtime hot-reload architecture).
- QYZ PN-21 Colossus Modernized Workshop package 3854895432.
- QYZ ADV Beacon CN Runtime 1.1.
- AdvancedArmor bridge render/crash fix artifacts from 2026-12-12.
- Runtime/localization deadlock-fix artifacts from 2026-12-12.
- Current station/end-outpost G6 diagnostic scripts.

Latest freeze observation before sync:
- Barotrauma 1.15.38.1 froze at mission settlement / "please wait" transition.
- Frozen process had zero CPU progress over a 3s sample while memory/thread counts stayed flat.
- The frozen process had loaded QuickBuyAll 1.9.3, not 1.9.4.
- Easy Outposts 3398330586 (package declares gameversion 1.12.6.2) was loaded and was isolated from the next startup as the strongest current transition-deadlock suspect.
- Latest save was backed up locally before process termination.
- After restart, QuickBuyAll_Loader.dll 1.9.4.0 and QuickBuyAll_Runtime.dll 1.9.4.0 were confirmed loaded; Easy Outposts was not loaded.

This branch is a preservation checkpoint, not a claim that every included experimental artifact is release-ready.

Incremental sweep after first push:
- Added QuickBuyAll 1.9.5 README/server acceptance workflow generated after the first checkpoint commit.
- Added latest QYZ-OMEGA R28 runtime submarine package.
- Added AdvancedArmor bridge crashfix snapshot and uploader source (source only; no build cache/credentials).

Final rescue sweep:
- Preserved all registered dirty legacy worktree files under worktree_rescue/ without altering their original branches.
- Preserved unpushed commit 26fce076 as a binary format-patch because local OAuth lacks workflow scope.
- Refreshed QuickBuyAll top-level files once more before final push.
