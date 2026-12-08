# Hostile candidate G5 campaign persistence — 2026-12-09

Authority: `docs/governance/SERVER_ACCEPTANCE_GATES.md` G5.  
Actions run: **48117721735** on `hostile-ecology-2026-12-08`.

The same fail-closed probe was used for all three candidate profiles:

1. materialize the exact candidate profile;
2. create a fresh multiplayer campaign on Barotrauma 1.15.34.1;
3. enter a real round with Dugong;
4. end the round and observe a non-empty `.save`;
5. cleanly terminate the first server process;
6. start a second independent server process;
7. reopen the same archived campaign save;
8. enter a real round again;
9. require zero material/hard errors and zero command errors.

This is G5 only. It does not claim A->B->C station transition (G6), long repeated lifecycle (G7), or exact final composition (G8).

## High Difficulty Hunting — PASS_PROFILE

Job **147659566460** — SUCCESS.

- exact candidate: Workshop **2750789266 高难狩猎**
- config SHA256: `793b8cb299be039a70b0251aab9aa7702ec0f662d428f79fa868b8c4d8c1f5fc`
- first process: server started, fresh campaign created, real round started, no probe error
- save size: **63,930 bytes**
- save SHA256: `af31a1e55753c53bfb9830bfe1e4e63c28a76eaddb7ef046b714eb0f5b1927b2`
- second process: same campaign loaded and a real round started
- Dugong identity receipt exists in both processes
- hard errors: **0**
- command errors: **0**

G5 = **PASS_PROFILE**. Exact authored mission G4 is independently proven by run 48113387974.

## AVP theme — PASS_PROFILE

Job **147659566030** — SUCCESS.

Exact roots:
- **2510534927 AVP-Aliens**
- **3659141035 AVP-Aliens CN patch**
- **2542258497 AVP-Predators**

- config SHA256: `d8f58570bfeab66c42cead2e0555aa1905a9f656b1276a3ad877305e1924f52e`
- first process: server started, fresh campaign created, real round started, no probe error
- save size: **64,570 bytes**
- save SHA256: `1a72f165d927ea8908e3b9fc74192f8a124391003377eb36a65ada3788793cd9`
- second process: same campaign loaded and a real round started
- Dugong identity receipt exists in both processes
- hard errors: **0**
- command errors: **0**

The same profile supplies G5 evidence to the Aliens and Predators candidate rows. It does not substitute for each theme's G4 content/behavior evidence, which remains separately tracked.

## Enhanced Pirates CORE — PASS_PROFILE

Job **147659566503** — SUCCESS.

Exact roots:
- **2559634234 LuaCsForBarotrauma**
- **2518816103 Barotraumatic**
- **3822006749 Kubek Advanced AI**
- **3790825866 Enhanced Pirates and Faction Bounty - Reconstructed**

Enhanced Pirates was **not** tested raw. Before materialization the workflow applied:
- current 1.15.34.1 Enhanced Pirates API compatibility patch;
- `scripts/patch_hostile_ai_stack_11534.py`, including the proven ShipCommandTweaks global Character order-hook repair.

Both patch reports returned PASS.

- config SHA256: `efa64f0546963b180ceee591e3cef311026178b4bd8bc9c8d0c285cb16c94cbb`
- first process: server started, fresh campaign created, real round started, no probe error
- save size: **63,966 bytes**
- save SHA256: `890a6f0920fe60875e0f2339cd52466a58eaf1c783896848209ab25672783300`
- second process: same campaign loaded and a real round started
- Dugong identity receipt exists in both processes
- hard errors: **0**
- command errors: **0**

G5 = **PASS_PROFILE** for the patched Enhanced Pirates CORE candidate. This does not transfer G5 to Adaptive Europa and does not erase the separate G8 EP/Adaptive route-ownership problem.

## Boundaries

- No result here satisfies G6.
- HDH reward settlement remains separate from its now-proven G4 state transition.
- AVP G7 and exact final composition remain open.
- Enhanced Pirates G7/final-composition status must use the patched payload and exact intended cross-stack.
- Adaptive Europa remains a separate candidate; its G4 bind/navigation gate is still active.
