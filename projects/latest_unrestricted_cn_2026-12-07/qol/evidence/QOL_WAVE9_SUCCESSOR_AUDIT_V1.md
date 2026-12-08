# QOL Wave9 successor audit V1

Scope: targeted successor pass inside the existing 1,488-candidate universe after Waves 1–8. This is not a broad Workshop rediscovery pass.

## Acquisition boundary

Independent Windows SteamCMD/key-aware scan:
`D:\baro_mod_sources\candidate_pool\language_filter_top1488_no_visible_english_v15_file_audited\actual_package_scan\keyaware_20261208_115809.json`

The user's Barotrauma client remained running. No live mod list, config, subscription or foreground window was changed.

SteamCMD returned the generic Valve `Download item ... failed (Failure)` for seven roots:
- 3153737715 Soundproof Walls 2.0
- 3123289876 Enhanced Immersion (Zoom only)
- 3349452723 Better Charging (WITHOUT DETERIORATION CHANGES)
- 3716489248 Missing No i dont think so!
- 3393519245 Traumatic Presence
- 3127723131 Sandbox Menu
- 3726361404 In Game Character Customizer

Those are **capture failures only**. They are not compatibility failures and are not used as negative runtime evidence.

One root produced a complete current payload in the Steam workshop downloads area:
- 3573721556 Hide Your Items / Cloaker

## 3573721556 — Hide Your Items / Cloaker

Actual payload:
- package name: `Hide Your Items Cloaker`
- modversion: **1.6**
- declared gameversion: **1.13.4.0**
- five files: `filelist.xml`, `cloaker.xml`, English/Russian/SimplifiedChinese text
- no Lua, C# or DLL
- native Simplified Chinese has the same four custom text keys as English
- no hard-coded English UI was found by the key-aware scanner

Implementation:
- one `Cloaker` Item inside an Override wrapper;
- one-slot contained-item UI;
- two buttons set the contained item's SpriteColor/InventoryIconColor transparent or restored;
- uses vanilla localization keys for select/detach/cleanup interactions;
- purchasable/fabricatable cosmetic utility.

Risk/value:
- no runtime code surface;
- read-only current-installed-Workshop XML scan found **0 occurrences of `Cloaker`**, so no current installed identifier collision was found;
- visual edge cases remain possible for wearables whose own definitions hide limbs/hair;
- useful but low global value relative to the already-selected UI/medical/inventory/command stack.

Decision: **OPTIONAL_TEST_LOW_PRIORITY_COSMETIC_CN**. Current installed-set collision scan is clean; keep it outside recommended staging because global value is low. Do not add to the recommended staging stack yet.

## 3153737715 — Soundproof Walls 2.0

Current public source is actively maintained and implements a complete audio-system layer: OpenAL effects, sound-path/occlusion logic, VOIP/radio processing and its own settings UI. This is valuable, but it is an audio/immersion subsystem rather than low-interference QOL.

Current bug/support material also demonstrates that audio-device/threading and effect-specific regressions have required targeted fixes. That is normal for the scope, but it confirms that this root deserves its own audio profile rather than riding the default QOL promotion path.

Decision: **OPTIONAL_MAJOR_AUDIO_PROFILE_NOT_DEFAULT_QOL**. No negative compatibility claim is made from the failed SteamCMD capture.

## 3123289876 — Enhanced Immersion (Zoom only)

Public description identifies it as client-side camera/zoom behavior and documents resolution/camera-state edge cases. Its value is subjective and it modifies the primary camera experience rather than closing an information/interaction gap.

Decision: **HOLD_DEFAULT_CAMERA_RISK**. It may remain an isolated visual option if later requested.

## 3349452723 — Better Charging (WITHOUT DETERIORATION CHANGES)

The maintained fork intentionally changes battery/oxygen charging behavior, charging time and resource/power semantics. It is gameplay/balance convenience, not UI-only QOL, and it already belongs naturally beside immersion/repair ecosystems.

Decision: **OPTIONAL_GAMEPLAY_BALANCE_NOT_DEFAULT_QOL**. Revisit only in a broader gameplay/immersive profile; do not spend default-QOL Windows acceptance budget here.

## 3716489248 — Missing No i dont think so!

Public/current collections still use this server-side stability QOL in December 2026. Its stated purpose is to prevent missing-entity errors from ejecting/crashing users back to the server menu.

This is the **highest-value unresolved Wave9 root** because a narrow fail-soft stability patch could have collection-wide benefit. However, current payload/source capture is still incomplete.

Decision: **REVIEW_HIGH_VALUE_STABILITY_CAPTURE_PENDING**. Next successor is actual package/source recovery and exact exception/error-path audit; do not promote from description alone.

## 3393519245 — Traumatic Presence

Discord/Steam rich-presence integration is an external presence feature, not campaign/UI information needed to play. Even if technically healthy, it has low value for the curated Chinese-first default and adds external integration surface.

Decision: **HOLD_DEFAULT_EXTERNAL_PRESENCE**. Failed payload capture is not treated as breakage evidence.

## 3127723131 — Sandbox Menu

This is a sandbox/admin/GM tool family rather than normal campaign convenience. It expands spawn/skill/buff/debuff and privileged control surfaces and therefore should not enter a normal campaign QOL stack.

Decision: **HOLD_DEFAULT_DEBUG_SANDBOX**. Retain only for dedicated testing/admin profiles.

## 3726361404 — In Game Character Customizer

Character customization is useful but materially changes multiplayer/client-server character appearance/control workflow and is cosmetic/administrative rather than low-interference campaign QOL.

Decision: **OPTIONAL_MAJOR_COSMETIC_PROFILE_CAPTURE_PENDING**. Current payload capture is still required before any runtime claim.

## Wave9 outcome

No new root is added to `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml` from this pass.

Priority successor:
1. recover/audit **Missing No 3716489248** current payload/source;
2. keep the remaining roots out of the low-interference default lane unless a separate audio/cosmetic/debug/gameplay profile is explicitly being built.

This preserves the current recommended staging focus: BetterHealthUI, ConditionBars Fixed, Remove GUI Restrictions, QuickInventoryKeys, All Jobs Lua, Medical Icons, More Orders, Press R and Simple Scannable Plants.
