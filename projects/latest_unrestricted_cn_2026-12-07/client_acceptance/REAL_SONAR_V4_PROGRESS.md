# REAL_SONAR V4 client acceptance — static checkpoint

Status: **CLIENT SMOKE PENDING**

Checkpoint: 2026-12-07 15:17 +08:00.

## Current content

- profile Workshop content present: 16/16;
- local support present: QYZ Barotraumatic CN Delta 1.0.282 + QYZ EA CN Delta 1.45;
- root: Real Sonar (Community Update) 2.4.0;
- declared gameversion: 1.15.34.1.

## Chinese static audit

The current Real Sonar root ships its own Simplified Chinese localization and NPC conversations.

`real_sonar_audit/REAL_SONAR_2.4.0_STATIC_AUDIT_V1.json` records:
- English text keys: 123;
- Simplified Chinese text keys: 123;
- missing Chinese keys: 0;
- extra Chinese keys: 0;
- placeholder mismatches: 0;
- key-parity result: PASS.

A broad heuristic scan also finds many English-looking XML/Lua literals, but most candidates are resource names, identifiers, fallback names or other non-render evidence. They are **not** being treated as a localization failure without client evidence.

## Remaining gate

Only a short client smoke is required for this first release scope:
1. activate exact REAL_SONAR V4;
2. reach/load a playable campaign;
3. confirm sonar UI/effects are functional and material player-facing text is Chinese;
4. graceful exit;
5. latest-log material-error scan.

Do not expand this into a full rewrite unless the smoke reveals a concrete visible problem.
