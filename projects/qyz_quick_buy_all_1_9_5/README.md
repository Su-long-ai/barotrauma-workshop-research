# QYZ Quick Buy All 1.9.5

Candidate after the 2026-12-12 live purchase audit.

## Fix

v1.9.4 could learn false consumption for utility/building items when station/submarine structure changed. Examples from the live state were blue wire target 310, red wire 168, water detector 83 and text display 63.

v1.9.5 separates adaptive-consumption learning from static utility reserves:

- Utility/building components remain auto-managed at their small BaseTarget.
- Utility/building components never contribute to EMA/peak/depletion consumption learning.
- Existing polluted utility learning is reset on v3 state migration.
- Medical, ammunition, critical consumables, food and materials remain adaptive.
- Manual targets still override the automatic target.
- Non-learnable items never carry LastEffectiveCount across round/station loads.
- ItemPrefab.IsModded is read reflectively so the same classifier source compiles against both client and DedicatedServer assemblies.

## Local acceptance before GitHub sync

- Client Runtime 1.9.5 build: 0 warnings / 0 errors.
- Trade classifier / commodity suite: 72/72 PASS.
- v1.8 adaptive logistics suite: 25/25 PASS.
- v1.9 safe sell prefix suite: 11/11 PASS.
- DedicatedServer probe project compiles against the local DedicatedServer.dll: 0 warnings / 0 errors.

The GitHub Actions workflow additionally installs the current dedicated server from SteamCMD, compiles against those exact server assemblies, loads a real server probe plugin twice, validates the full runtime ItemPrefab registry, and uploads logs/results.
