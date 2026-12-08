# AI Gear Up × Kubek compatibility gate V1

## Current actual-package evidence

AI Gear Up Workshop 3851478070 was downloaded through the independent Windows SteamCMD worktree while the user's active Barotrauma client was left untouched.

- package: 1.2.1
- declared game: 1.15.34.1
- native client/server assemblies for Windows, Linux and Mac
- source included
- 22 English + 22 Simplified Chinese + 22 Traditional Chinese text keys
- zero Barotrauma content definitions/Overrides
- default binding F6; Shift + configured binding opens the per-bot profile menu
- campaign state and per-bot profile persistence use CharacterInfo/campaign save paths
- current native patch surface includes HumanAIController suit retention plus CharacterInfo save/load persistence

## Kubek conflict classification

The current installed Advanced AI / Kubek package 3822006749 has independent gear, suit, oxygen and refill behavior. Its current configuration defines `SmarterLoadItems` enabled by default, including oxygen-tank loading. AI Gear Up's own compatibility documentation requires that automatic refill behavior to be disabled when combined.

A current local source search found no direct Kubek patch of `HumanAIController.UnequipUnnecessaryItems`, so the known conflict is primarily **task/gear/refill ownership**, not an exact shared Harmony method.

## Required isolated configuration

Before testing `QYZ_TEST_KUBEK_AI_GEAR_UP_QOL_V1.xml`:

1. Use a copied/isolation Kubek configuration, not the live user's current settings.
2. Disable the Kubek `SmarterLoadItems` section.
3. Leave the rest of Kubek at the accepted baseline unless the test identifies a narrower conflict.
4. Never enable old All Crew Suit Up 3768475510 alongside AI Gear Up.

## Acceptance sequence

- clean startup with both code mods;
- F6 on/off for all AI;
- Shift+binding per-bot profile selection;
- oxygen replacement and exosuit fuel handling;
- normal Kubek repair/rescue/mining-order behavior while AI Gear Up is idle;
- no duplicate fetch/refill loops;
- outpost transition;
- campaign save, full reload and state restoration;
- longer-round check for hitches / repeated task churn.

No client acceptance is claimed here. The active Barotrauma process was intentionally not modified or restarted.
