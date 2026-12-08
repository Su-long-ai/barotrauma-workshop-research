# Translation support version binding registry

Added SUPPORT_BINDINGS.csv and automatic root-modversion comparison.

A support package that was validated against a specific root version now fails closed as SUPPORT_VERSION_DRIFT when the actual Workshop root modversion changes. This is independent of Barotrauma game-version drift.

Initial registry covers current high-value translated roots: Kubek, Enhanced Armaments, FFE, Tidebreaker, BetterHealthUI, NTCS, EK Armory/Gunnery/Utilities, Barotraumatic, Combat Overhaul Legacy, ConditionBars fixed, More Orders and Medical Icons.
