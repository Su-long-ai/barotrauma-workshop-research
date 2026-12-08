# B0 localization drift ledger — 2026-12-08

This ledger resolves two apparent conflicts between the 275-target localization audit and the later exact B0 release profile.

## Exact B0 authority

Source: `docs/preplay/collection/B0-server-evidence.json`

- runtime source commit: `60890d66644d370dc6e7962201cbc01f460b893e`
- game version: `1.15.34.1`
- exact profile: `release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml`
- profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- semantic profile SHA-256: `cc1a36e0b628679409451fe073279e7be146d76e38dab97720e33adcd2fb9fed`
- the exact profile requires `QYZ ADV Beacon CN Runtime 1.0` and `QYZ Kubek CN Full 3.5.6`.
- both Bastion F and D-15 fresh/reload lifecycle receipts contain `ADV Beacon CN=true` and `Kubek AI runtime=true`.

The canonical copies below are byte-identical Git blobs from that runtime source commit. No package was regenerated for this import.

## ADV Beacon Stations — 2544952900

Current B0 support is **QYZ ADV Beacon CN Runtime 1.0**, not the later experimental 1.4 branch.

Canonical payload:
`docs/preplay/localization/support/QYZ_ADV_Beacon_CN_Runtime_1.0`

Source blobs:
- `filelist.xml`: `b654892184859b5df6c3c888b83d56963e42a58b`
- `README.md`: `f77a9cc7034c0454306856de98a9f134384a43cc`
- `ADV_LABEL_TRANSLATIONS.tsv`: `10742873844de3fe10cb33a977385aede4970c64`
- `Texts/SimplifiedChinese.xml`: `902345f724d6d47184385c2b237d83e892971177`
- `Lua/Autorun/adv_beacon_cn_runtime.lua`: `f3de00a5d159de449e039c42c42fd2de9f4a5d63`

The package depends on Workshop `2544952900` and LuaCs `2559634234`, both ordered below the support package. It contains 233 exact ItemLabel translations, narrowly scoped dynamic rules, and six support-craft name/description entries.

### Candidate 1.4: analyzer bug corrected, still not B0-promoted

The later `QYZ ADV Beacon CN Runtime 1.4` route run originally committed `pass=false` only because the V14 analyzer still required the literal marker `runtime support loaded v1.3`.

The immutable raw log blob `9c59a0adaaa0bbabcb9ac8a7b0a167f97f09c6ea` actually contains the v1.4 load marker. Re-analysis after fixing the detector proves:

- 12/12 real rounds started;
- ADV Beacon loaded;
- QYZ ADV CN Runtime **v1.4** loaded;
- New Wrecks loaded;
- maximum cumulative patched labels = 33;
- 12 unresolved-count samples, all exactly 0;
- 0 severe errors;
- corrected isolated-runtime result = **PASS**.

The detector fix is commit `cc4324f97f99ea07806ecba2cec331550ae20714`; the route re-analysis receipt is `bd49e583da2da7c6f7e67ea06d599a1550719edd`.

This does **not** replace B0's 1.0 support automatically. V1.4 remains an independently tracked support candidate until exact B0 G8 composition and graphical-client visibility are accepted.

## Advanced AI / Kubek — 3822006749

Current B0 support is **QYZ Kubek CN Full 3.5.6**.

Canonical payload:
`docs/preplay/localization/support/QYZ_Kubek_CN_Full_3.5.6`

Source blobs:
- `filelist.xml`: `85fd811ac65be0a62946ad0cc780500b1749f17f`
- `README.md`: `efc7c5d0f0c07a011192232728b0ea72eb1bed0f`
- `VALIDATION.json`: `29fcd5cba3b4f7b951f6f5de91c812056c4cb37d`
- `Texts/SimplifiedChinese.xml`: `e858d00556afa4e4c942313f0c619d9052157fdc`

Validation is exact against root Workshop `3822006749`:

- root modversion `3.5.6`
- root gameversion `1.15.34.1`
- expected hash `D511E8F2EEE01241D226458CC0FD4C6F`
- 309 root Text keys / 309 carried keys
- 0 missing keys
- 0 retired keys
- 0 placeholder errors
- text reused unchanged from 3.5.5
- validation `pass=true`

This closes **Text XML drift** only. It does not erase the separate hard-coded Lua/C# UI blocker already identified by localization closure; the package intentionally contains no code and does not alter AI behavior.

## Closure interpretation

The 275-target audit remains useful as the broad static snapshot, but these two B0 entries have later exact-profile evidence:

- ADV Beacon's old `SUB_TEXT_RUNTIME_GATE` snapshot is superseded for the current B0 profile by the proven 1.0 runtime support package.
- Kubek's old 3.5.5 support reference is superseded for Text XML by the exact 3.5.6 validation above; hard-coded code UI remains a separate gate.

No Steam collection or live Barotrauma configuration is changed by this ledger or by canonicalizing the support payloads.
