# Hostile candidate G7 lifecycle stability — 2026-12-09

Actions run: **48119578636** on `hostile-ecology-2026-12-08`.

All three candidate profiles reuse the exact G5 load order. Each profile was exercised
through three independent Dedicated Server processes against one campaign save:

1. fresh campaign + real round + EndRound/save;
2. clean process restart + same campaign reload + real round + EndRound/save;
3. second clean restart + same campaign reload + real round + EndRound/save.

Each real round was held for **70 s** under process-family RSS/thread sampling.
The gate also required the server to remain responsive after EndRound, a non-empty
save after every cycle, zero hard/material errors, zero command errors, and no
obvious RSS/thread runaway.

This is G7 lifecycle evidence only. It does not satisfy G6 or exact final-composition G8.

## High Difficulty Hunting — PASS_PROFILE

Job **147666192286** — SUCCESS.  
Config SHA256: `793b8cb299be039a70b0251aab9aa7702ec0f662d428f79fa868b8c4d8c1f5fc`.

Cycle 1:
- fresh campaign, real round, responsive after EndRound;
- save SHA256 `7332971323532879708347a0d9b448cc4869bdcb2915dd0c7f24a396adf6d751`;
- RSS 598.77 -> 608.47 MiB, max 608.47, delta +9.70;
- threads 28 -> 22, max 28;
- 0 hard / 0 command errors.

Cycle 2:
- clean-process campaign reload + real round;
- save SHA256 `34d12701e1fef93be2fafe0ac65755bf7b1e9ecce2cfdb364e835951a5bd49d2`;
- RSS 616.39 -> 476.95 MiB, max 616.82, delta -139.44;
- threads 22 -> 21, max 22;
- 0 / 0 errors.

Cycle 3:
- second clean-process reload + real round;
- save SHA256 `1e0f8116e28edf2c54dd4df8704b9e544ee19661e5daaf98f1201020c41cdab5`;
- RSS 648.59 -> 492.68 MiB, max 649.02, delta -155.91;
- threads 22 -> 21, max 22;
- 0 / 0 errors.

G7 = **PASS_PROFILE**.

## AVP theme — PASS_PROFILE

Job **147666192747** — SUCCESS.  
Exact profile: AVP Aliens + CN + Predators.  
Config SHA256: `d8f58570bfeab66c42cead2e0555aa1905a9f656b1276a3ad877305e1924f52e`.

Cycle 1:
- save SHA256 `2ac1839efd9c3a4e1e8aa39c1ea798011f4a86db51419f0ad383b133ab9fd817`;
- RSS 584.80 -> 597.50 MiB, max 597.50, delta +12.70;
- threads 28 -> 22, max 28;
- 0 / 0 errors.

Cycle 2:
- save SHA256 `d814e4e96e04aba4138275656c9fa123a82916f11a8a0bb4e98e5ce475ee2c0c`;
- RSS 628.07 -> 583.88 MiB, max 628.10, delta -44.19;
- threads 22 -> 21, max 23;
- 0 / 0 errors.

Cycle 3:
- save SHA256 `b57aa5b9a60058e6123d5c1d32fd1eb80a8bf952868f934bf23798f528031486`;
- RSS 531.32 -> 505.89 MiB, max 531.32, delta -25.43;
- threads 22 -> 22, max 23;
- 0 / 0 errors.

All three cycles reached a real round and remained responsive after EndRound.
G7 = **PASS_PROFILE** for both AVP candidate rows.

## Enhanced Pirates CORE — PASS_PROFILE

Job **147666192878** — SUCCESS.  
Exact roots: LuaCs + Barotraumatic + Kubek + Enhanced Pirates.  
Enhanced Pirates was tested with the current 1.15.34.1 API patch and
`patch_hostile_ai_stack_11534.py`, not raw Workshop source.  
Config SHA256: `efa64f0546963b180ceee591e3cef311026178b4bd8bc9c8d0c285cb16c94cbb`.

Cycle 1:
- save SHA256 `42b6192413eef2f667e1618d4c1ded231171f8c7da6b459259de082364f0ca38`;
- RSS 1354.28 -> 1370.83 MiB, max 1370.83, delta +16.55;
- threads 38 -> 22, max 38;
- 0 / 0 errors.

Cycle 2:
- save SHA256 `cc5d72afe91bda4bc137dbb41ed0dcaba63f0ff1a1e3ba355259c1a18d7cd594`;
- RSS 1312.61 -> 1266.14 MiB, max 1313.05, delta -46.47;
- threads 22 -> 22, max 23;
- 0 / 0 errors.

Cycle 3:
- save SHA256 `dbc38b9b0d2044a8ba400c9ad2af0450a3bc92ecc9d7cae342f83b11345ac62b`;
- RSS 1253.84 -> 1194.80 MiB, max 1254.22, delta -59.04;
- threads 22 -> 22, max 23;
- 0 / 0 errors.

G7 = **PASS_PROFILE** for the patched EP CORE candidate. Raw EP remains unsupported.
Adaptive Europa is not included in this G7 result; EP+Adaptive remains a separate G8/topology problem.

## Boundaries

- G6 remains independent and pending.
- HDH exact G4 and G5 are independently proven; reward settlement remains separate.
- AVP exact representative G4 and G5 are independently proven.
- EP G4 production behavior witness is being tested separately.
- No row in this document is an exact strong-fleet/military final-composition G8 proof.
