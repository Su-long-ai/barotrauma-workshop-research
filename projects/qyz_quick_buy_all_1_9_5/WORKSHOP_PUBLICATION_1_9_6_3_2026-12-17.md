# QYZ Quick Buy All 1.9.6.3 published to the existing Workshop item

The original [public Workshop item 3854340017](https://steamcommunity.com/sharedfiles/filedetails/?id=3854340017) was updated in place on **2026-12-17 at 14:48:58 UTC (22:48:58 Beijing)**. The title **QYZ Quick Buy All**, ownership, visibility **Public**, existing subscriptions and collection membership were not changed. No new item was created.

## Exact release provenance and validation boundary

- Production code source `5ad193a1735781346007a6c2182bf1c4e16f7d29`; the matching private 1.15.40.0 packaging changed only the package manifest's declared game version from 1.15.38.1 to **1.15.40.0**.
- [Official 1.15.40.0 dedicated QBA evidence](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/50068530655): real registration plus two fresh-process probe runs; 1,335 prefabs, 53,400 repeat classifications, 136 ammo witnesses and deterministic results. Dedicated evidence is not a graphical purchase or graphical save/reload claim.
- The prior version, 1.9.6.2, had real graphical acceptance; new-version graphical client acceptance was not run and was not used as a release gate for this direct update. Ordinary installed-client startup for 1.9.6.3 was not tested in this turn; the active game, live saves and installed Workshop cache were not modified. This was not publication of the separate Cache Bridge or R69 submarine.

## Steam submission and independent public byte readback

Original owner session preflight confirmed item, owner, title, Public visibility, and prior December 15 release timestamp. Official Steamworks submitted only the new item contents and changelog, returned **OK** for **3854340017**, and did not require a new Workshop terms agreement. A separate owner query confirmed the new timestamp above and preserved identity/visibility.

An independently initialized, anonymous SteamCMD installation downloaded the public item into a new disposable directory (exit **0**, no local subscription/activation operation). It returned exactly the five package files, all byte-identical to the release candidate:

| File | SHA-256 |
| --- | --- |
| `filelist.xml` | `d15ba784fb5b407aa16ed53f636d08bb404132f687c728e018b28f25c9f47f62` |
| `PluginInfo.Loader.xml` | `deb18f235b776e24492ae34bb9e2bf1eb854f5bc0fdd063b37677cec964142f1` |
| `PluginInfo.Runtime.xml` | `2788465746aac90545f5bf61b68bab843840db0527efefffe7516cbbf4996e68` |
| `bin/QuickBuyAll_Loader.dll` | `16269fca9ed9c17409c9a7bf090b1d89f756b3d039b0bab46ce95dc277911f86` |
| `bin/QuickBuyAll_Runtime.dll` | `f114697b5d5c0cda15fc69bcee7bcab9778a0ea69b03cd69d2411539969dcc61` |

The package contains no graphical acceptance harness, testing debug build, or player state. There is no reason to resend this update.
