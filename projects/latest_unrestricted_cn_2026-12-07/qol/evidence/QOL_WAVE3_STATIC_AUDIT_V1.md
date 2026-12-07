# QOL wave 3 current-package static audit V1

Evidence: GitHub Actions **47894414016 — PASS**. The run downloaded all four candidates from the live Steam Workshop with SteamCMD and parsed the current packages with zero XML parser errors.

| ID | Candidate | Current payload | Static surface | Provisional route |
|---|---|---|---|---|
| 3732248096 | Ammo Storage | 1.10.6 / game 1.15.34.1 | 22 files; XML only; native Simplified Chinese; 4 exact vanilla ammo-rack override IDs | OPTIONAL_DEEP_REVIEW_OVERRIDE |
| 3646358075 | IO Storage | 2.1.2 / game 1.15.34.1 | 23 files; 9 DLLs; XML items; EN/RU/ZH-CN; no XML Override found | OPTIONAL_MAJOR_PROFILE_DEEP_REVIEW |
| 2652506080 | Better XP Rates | 1.3.0 / game 1.15.34.1 | 6 files; 2 DLLs; PluginInfo only; 0 content definitions/overrides | OPTIONAL_DEEP_REVIEW_NEAR_MAIN |
| 3622045010 | JanitorPlus | 1.0.14 / game 1.15.34.1 | 13 files; XML only; EN/RU; root Override of scr plus mop/decal content | OPTIONAL_DEEP_REVIEW_CN_OVERRIDE |

## Exact override findings

### Ammo Storage

The generic analyzer under-counted root-level `<Override>` documents, so a second semantic walk was used. The live `override.xml` owns these identifiers:
- `railgunshellrack`
- `coilgunammoshelf`
- `railgunshellrackwrecked`
- `coilgunammoshelfwrecked`

This is not a low-interference inventory skin. It must be compared against the current arsenal/world stack before any default profile.

### JanitorPlus

The live `scr.xml` is a root-level `<Override>` and owns identifier `scr`. The package also adds mop and decal content and currently ships English/Russian text only.

## Promotion rule

Manifest version 1.15.34.1 is useful evidence, not a compatibility verdict. Wave3 candidates stay provisional until the deep run decompiles plugin DLLs and prints the exact override/content semantics.
