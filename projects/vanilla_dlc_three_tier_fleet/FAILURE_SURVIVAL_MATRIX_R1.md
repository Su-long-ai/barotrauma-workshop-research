# QYZ 三舰故障生存矩阵 R1

状态：DESIGN_ONLY / OWNER_REVIEW_PENDING

本矩阵定义“强生存”到底是什么意思。不是墙体血量高，而是失去某些区域后仍保留明确能力。

Legend:
- FULL = 基本正常
- DEGRADED = 降级但可操作/返航
- EMERGENCY = 仅保命/抢修
- LOST = 该能力允许完全失去

## QYZ-I

| 故障 | Cargo | Oxygen | Navigation | Propulsion | Drainage | Combat |
|---|---|---|---|---|---|---|
| Cargo A 全淹 | 60 crates remain | FULL | FULL | FULL | DEGRADED local | FULL |
| Main Oxygen 失效 | FULL | Emergency core | FULL | FULL | FULL | FULL |
| Main Bridge 全淹 | FULL | FULL | Backup Nav | FULL | FULL | DEGRADED |
| Engine A 失效 | FULL | FULL | FULL | DEGRADED | FULL | FULL |
| Reactor 短时离线 | FULL | Battery-backed | Battery-backed | EMERGENCY/limited | Core pumps | DEGRADED |
| Fore impact buffer destroyed | FULL | FULL | FULL | FULL | Fore degraded | Fore weapon may degrade |

最低要求：以上任一单故障都不应导致立即弃舰。

## QYZ-II

| 故障 | Cargo | Oxygen | Command | Propulsion | Drainage | Combat |
|---|---|---|---|---|---|---|
| Cargo A 全淹 | 120 remain | FULL | FULL | FULL | local lost | FULL |
| Cargo B 全淹 | 132 remain | FULL | FULL | FULL | local lost | FULL |
| Cargo C 全淹 | 132 remain | FULL | FULL | FULL | local lost | FULL |
| One Oxygen失效 | FULL | other half + cross-feed | FULL | FULL | FULL | FULL |
| Main Bridge失效 | FULL | FULL | Secondary Control | FULL | FULL | DEGRADED |
| One LIFE bus失效 | FULL | DEGRADED | DEGRADED | FULL | >=half local pumps | FULL |
| One Engine失效 | FULL | FULL | FULL | DEGRADED | FULL | FULL |
| One battery zone destroyed | FULL | FULL | FULL | FULL | FULL | FULL |
| Reactor短时离线 | FULL | Battery-backed | Backup controls | limited | core pumps | DEGRADED |

组合目标：
- Main Bridge + Cargo A 同时失守 -> Secondary Control + 120 crates + propulsion remain
- One Oxygen + one LIFE bus失效 -> 至少 Emergency core 可生存

## QYZ-III

| 故障 | Cargo | Oxygen | Command | Propulsion | Drainage | Combat |
|---|---|---|---|---|---|---|
| Any 1 Cargo lost | 216 remain | FULL | FULL | FULL | local lost | FULL |
| Any 2 Cargo lost | 144 remain | FULL | FULL | FULL | degraded local | FULL |
| One Main Oxygen lost | FULL | FULL/near-full | FULL | FULL | FULL | FULL |
| Two Oxygen lost | FULL | Emergency core | Secondary CIC | FULL | core drainage | DEGRADED |
| Main Bridge lost | FULL | FULL | Secondary CIC | FULL | FULL | DEGRADED |
| One power domain lost | FULL | >=Emergency LIFE | Secondary CIC | depends on domain | >=core pumps | DEGRADED |
| Engine Room A lost | FULL | FULL | FULL | Engine B return | FULL | FULL |
| Engine Room B lost | FULL | FULL | FULL | Engine A return | FULL | FULL |
| One battery compartment lost | FULL | FULL | FULL | FULL | FULL | FULL |
| Reactor temporarily offline | FULL | Emergency core | Secondary CIC | limited/emergency | core pumps | DEGRADED |
| One main corridor flooded | FULL | FULL | alternate route | FULL | local degraded | FULL |

旗舰组合目标：
1. Main Bridge + Forward Cargo + Engine A lost:
   - Secondary CIC
   - 216 crates
   - Engine B return
   - LIFE remains

2. LIFE-A + one Main Oxygen + Medbay-adjacent flooding:
   - LIFE-B/Emergency
   - Second main or emergency oxygen
   - Secondary CIC
   - core pumps

3. Main Engineering fire + 2 Battery groups lost:
   - at least 6 Battery groups remain if one compartment; >=4 if damage crosses two compartments
   - Emergency LIFE remains physically separate

4. Two Cargo zones lost + one main corridor blocked:
   - 144 crates remain
   - alternate personnel route remains

## 家族级禁止项

设计审查时直接拒绝：
- 一个房间同时包含全部 Battery + Reactor
- 一个房间同时包含所有 Oxygen
- 一个 cargo hull 承担 >50% 全舰货运
- 一个 Junction room 控制全部 LIFE/PROP/WEAPON
- 一个 ladder shaft 是唯一上下通路（T2/T3）
- 一个 Engine Room 被毁 = 0 propulsion（T2/T3）
- 一个 ammo magazine 被毁 = 全舰武器无弹
