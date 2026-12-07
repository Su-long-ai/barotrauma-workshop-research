# Hostile Ecology Round 09 — Windows Wave 4

Date: 2026-12-08
Target: Barotrauma 1.15.34.1
Run: 47897214044

All five Windows jobs passed compile/load/startup.

## EuropaWar — 2902324647

Profile: Barotraumatic + Kubek + EuropaWar.

- Windows startup PASS.
- Current Workshop package manifest still targets 1.8.8.1.
- Static package audit finds 132 top-level definition candidates, no Lua/C# patch surface, and zero exact top-level definition collisions with Barotraumatic or Kubek.

Decision: promote from generic HOLD to OPTIONAL behavior-gated experiment. Its broad enemy roster is high-value for “player strong, enemies strong”; old-version mission/event behavior must still be proven.

## Enhanced Husks — 3101033027

Profile: Barotraumatic + Kubek + Enhanced Husks.

- Windows startup PASS.
- Zero exact top-level definition collisions with Barotraumatic/Kubek.
- Old 1.7.7.0 manifest.
- Expanded audit confirms a large exact shared identifier surface with Improved Husks.

Decision: OPTIONAL isolated behavior gate, never stack with Improved Husks. Required proof is infection/transformation/antidote/save persistence and performance, not more startup testing.

## Barotraumatic Nightmare — 2538084355

Profile: Barotraumatic + Kubek + Nightmare.

Startup PASS, but no promotion: its purpose is deliberately extreme continuous pressure and conflicts with the layered-ecology pacing goal. Keep as stress/performance profile.

## Dickard's Wrath — 3382275716

Profile: Barotraumatic + Kubek + Dickard's Wrath.

Current 1.15.34.1 package and Windows startup both PASS, with zero exact Barotraumatic/Kubek top-level definition collisions.

Still HOLD for default ecology because the package changes jobs/infection/balance far beyond the specific boarding value and duplicates roles already available from narrower enemy routes. Retain as an implementation/reference source.

## BT-EW-T.S.M EventSet ALPHA — 3146260597

Profile: Barotraumatic + Kubek + EuropaWar + EventSet.

Windows startup PASS. However expanded static audit finds generic EventSet IDs shared with several other ecosystem routes. That is a semantic/event-ownership problem, not a loadability failure.

Keep as a dedicated compatibility/event-topology profile, not a free additive MAIN package.
