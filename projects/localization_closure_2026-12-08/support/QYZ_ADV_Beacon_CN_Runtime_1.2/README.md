# QYZ ADV Beacon CN Runtime 1.2

Scoped runtime localization support for ADV Beacon Stations (Workshop 2544952900).

v1.1 proved 12/12 round starts, no severe errors, and 7,541 scoped runtime translations, leaving only two one-off dynamic labels across the entire 12-round sample:
- `ORANGE LINE: NEXT SHUTTLE TO "KRYTOGORSK CITY" IN 26 MIN...`
- `CLOSED`

v1.2 adds only those two residual forms: one bounded dynamic Orange Line formatter plus the exact CLOSED token. The scope remains limited to known ADV Beacon submarine names. No global fuzzy replacement is used.
