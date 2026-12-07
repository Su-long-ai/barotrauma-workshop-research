# QYZ Hostile Military Bridge V1

Purpose: optional cross-route bridge between the current military stack and Enhanced Pirates hostile-human NPCSets.

This is intentionally narrow:
- it does not copy or override the full NPCSet XML;
- it mutates only selected existing HumanPrefab itemsets after content loading;
- a weapon and its verified compatible ammo are replaced together;
- if an itemset also contains another weapon that shares the old ammo, the migration is skipped;
- Recruit and boss tiers are not globally upgraded;
- MID uses EA, HEAVY uses FFE, ELITE uses Tidebreaker.

Current mappings:
- coalition/separatist security gunner: vanilla SMG -> EA scp_smg9mp + scp_9mmsmgmag;
- coalition/separatist security brute: vanilla shotgun -> FFE sgt_spas12 + heavyshotshell;
- coalition security elite: vanilla assault rifle -> Tide MK47_DMR_ALB + Vanguard_Normal_Magazine;
- separatist security elite: vanilla SMG -> Tide MK12A_SMG_ALB + SMG_Normal_Magazine;
- separatist gunner: vanilla assault rifle -> EA scp_scar16 + scp_556mag.

The bridge is not part of default MAIN until compile/load evidence plus patched Enhanced Pirates integration and hostile round/mission behavior gates pass.
