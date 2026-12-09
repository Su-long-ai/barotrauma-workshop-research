# 乾元 III · R1 详细设计稿

状态：DESIGN_ONLY / OWNER_REVIEW_PENDING / NO_RUNTIME_TESTS

定位：**最终通关移动基地 / 高生存囤货型深海旗舰**
- Tier 3 / Attack
- Crew 6–12；核心目标是 4–6 人 + bots 也能运行
- 288 crates
- >=1600 fixed storage slots
- 10–12 weapon stations
- 1 个实用附属艇接口上限
- <=1900 items / <=350 logic
- 不追求“系统最多”，追求“坏很多东西仍然活着”

## 1. 四层总体结构

主人员活动尽量集中在上三层；第四层主要承担压载、军械、辅助系统，避免旗舰变成上下班模拟器。

### Deck 1：Command / Medical / Emergency
1. 艏部传感/武器控制
2. 主舰桥
3. Main CIC / Status
4. 主医疗舱
5. Emergency LIFE
6. Secondary CIC / Backup Nav
7. 上部 Docking
8. 上部 EVA
9. 艉部防御控制

### Deck 2：Logistics / Fabrication / Core Engineering
10. Forward Cargo（72）
11. 前军械
12. Fabrication A
13. Central Logistics
14. Fabrication B / Deconstructor
15. Main Engineering Control
16. Reactor Compartment
17. Secure Cargo（72）
18. 后军械
19. Aft Cargo（72）

### Deck 3：Crew / Utility / Propulsion
20. Forward DC
21. Crew / Supplies
22. Medical Reserve / Quarantine
23. Central Cargo（72）
24. Auxiliary Engineering
25. Main Battery Bank A/B
26. Lower EVA
27. Propulsion Control
28. Engine Room A
29. Engine Room B
30. Aft DC

### Deck 4：Flood / Ballast / Heavy Systems
31–36. 至少 6 个 ballast/flood zones
37. Lower weapon bay
38. Torpedo / heavy ammo isolated magazine
39. Auxiliary craft interface
40. Emergency battery compartment
41. Bilge / pump control zones

## 2. Cargo

4 区 × 72 crates = 288。

- Forward Cargo：高周转采购
- Central Cargo：制造原料/常规库存
- Aft Cargo：燃料/低频长期储备
- Secure Cargo：任务货、稀有品、高价值物资

每区：
- 独立水密
- 独立 detector+pump
- 独立灭火点
- 至少两区不共享同一主走廊暴露面

失去 1 区：216 crates remain
失去 2 区：144 crates remain

## 3. Fixed Storage >=1600

- Fabrication/materials >=525
- Engineering/fuel >=280
- Medical >=280
- Crew/general >=140
- Weapons >=245
- Damage-control quick caches >=130

高危军械必须与医疗、CIC、Reactor 分舱。

## 4. Power

至少四个物理配电域：
- Command/LIFE-A
- Core/LIFE-B + Utility
- Aft/PROP
- Weapon/Auxiliary

8 batteries，至少分布在 4 个不同舱：
- Forward pair
- Core pair
- Aft pair
- Emergency pair

设计目标：
- 失去任一 battery compartment 仍有 75% 组数
- 失去一整个配电域，Emergency LIFE 仍维持 CIC/氧气/核心排水
- Weapon 不允许把 Command LIFE 拉黑
- Engine A / B 各有独立末端供电路径

## 5. Oxygen

3 个物理隔离氧源：
- Main Forward/Core Oxygen
- Main Aft Oxygen
- Emergency LIFE Oxygen

任一单氧源失效不影响全舰。
任意两个失效时，应急氧至少维持：
- Secondary CIC
- Medbay core
- Engineering control
- 一条主人员通路
- 一个 EVA

## 6. Flood Control

- >=6 ballast/flood groups
- 所有关键干舱局部 sump
- cargo 4 区各自 sump
- Reactor/CIC/Medbay 不共享唯一排水链
- 两条主纵向通路至少有一条在一侧严重破舱时仍可能通行
- 禁止开放式 ballast

## 7. Damage Control

4 个完整 DC station：
- Forward
- Mid-Forward
- Mid-Aft
- Aft

>=16 suits
>=8 oxygen shelves
>=16 extinguisher points

每个 DC station 都有：
- welding
- mechanical/electrical tools
- oxygen
- extinguisher
- 常用抢修材料

## 8. Citadel

核心防护不是一间“无敌房”，而是多舱 Citadel：
- Bridge
- Main CIC
- Secondary CIC
- Medbay
- Emergency LIFE
- Main Engineering Control

采用局部双层/间隙防护，不全舰无脑双甲。

## 9. Propulsion

- 两套主要推进单元，物理/供电分离
- 允许 1 套短时 emergency thrust / DLC propulsion
- 一侧 propulsion 完全失效仍能返航
- 不允许单一 Engine Room 火灾导致全舰完全失去推进

## 10. Situational Awareness

旗舰必须信息强，但逻辑简单：
- flood zone status
- fire warning
- LIFE bus status
- reactor/battery status
- propulsion status
- 8方向 threat/impact indication（若实现成本合理）

不做：
- 大量花哨动画面板
- 全自动战斗
- 复杂语音系统作为必要功能

## 11. Auxiliary Craft

最多 1 个：
- 必须有明确战术/维修用途
- 主舰不能依赖它才能活
- docking/waypoint/performance 不过就删除
- 不为“旗舰看起来高级”强行保留

## 12. 多故障生存目标

旗舰必须面向组合故障：
- 主舰桥失效 + Forward Cargo 淹没 + Engine A 失效
- Main Oxygen 失效 + LIFE-A 断电 + Medbay 邻舱进水
- 主工程火灾 + 2 组 Battery 损失
- 2 个 Cargo zones 完全失守
- 一侧 weapon system + 一条主人员通道失效
- Reactor 短时离线，Emergency LIFE 仍维持 Secondary CIC / oxygen / drainage / basic steering

## 13. 性能纪律

即使是移动基地：
- <=1900 items
- <=350 logic
- 10–12 weapon stations
- 1 auxiliary craft max

超预算时删除顺序：
1. 装饰
2. 非必要状态灯
3. 重复逻辑
4. 花哨自动化
5. 次要便利系统

最后才动：
- Cargo
- LIFE
- Damage Control
- AI pathing
- Core redundancy
