# Compatibility / overlap graph v1

This graph records only edges that materially affect composition. Absence of an edge is **not** proof of compatibility.

## Weapon architecture

The default must choose one major weapon/combat route:

- **Route A — Enhanced Armaments (+ selected FFE/support):** strongest current ecosystem integration, current Chinese options, explicit Advanced AI support.
- **Route B — EK Definitive:** cohesive all-in-one EK interpretation, but explicitly does not play well with EA and cannot coexist with other EK versions.
- **Route C — EK Remastered modules:** Chinese-friendly modular EK route; cannot be mixed with EK Definitive.
- **Route D — Combat Overhaul Legacy:** still actively maintained; author says other Combat Overhauls are its main hard conflict and explicitly recommends Barotraumatic/world-content pairings.

Do not interpret this as eliminating B/C/D. They remain in the collection as alternate enable profiles.

## Medical / AI

- Old Lua Neurotrauma is superseded; the medical route is **Neurotrauma CS**.
- Advanced AI currently has explicit integration for **Enhanced Armaments + FFE** and **Neurotrauma CS**.
- Advanced AI must not be stacked with other crew-AI overhauls.
- Current Chinese coverage for Advanced AI is unresolved: the author-linked Simplified Chinese patch still targets Kubek 3.2.10 / Barotrauma 1.13.5, while the root is already 3.5.x / 1.15.34.1.

## World/content

- Baroverhaul explicitly states compatibility with Barotraumatic and Neurotrauma, and provides patches for several immersive/reactor mods.
- T.S.M remains a strong native-Chinese world/mission candidate. Its coexistence with the exact final Baroverhaul + Barotraumatic + weapon stack remains a runtime test, not an assumed conflict.
- DynamicEuropa is kept only for a **no-DLC alternate profile** until its current DLC incompatibility warning is removed.

## Sonar

- Use the Companion-era **Real Sonar Community Update instead of the original Real Sonar**, never both.
- Real Sonar Community Update and Tactical Sonar are treated as alternate sonar profiles until runtime comparison.

## Translation

Translation packages do not get authority to pull arbitrary gameplay mods into the enabled set. For every selected root, bind only the exact current Chinese support needed for that root.
