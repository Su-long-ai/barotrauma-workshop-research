# 乾元 II · R1 详细设计稿

状态：DESIGN_ONLY / OWNER_REVIEW_PENDING / NO_RUNTIME_TESTS

定位：**大型高生存囤货型远征巡洋舰**
- Tier 2 / Attack
- Crew 4–8，最低目标 2–3 人 + bots 仍能维持核心航行与损管
- 192 crates
- >=1050 fixed storage slots
- 三层主体，避免 T1 横向无限拉长
- 强度重点：分区、冗余、物流、维修效率

## 1. 舱室布局

### 上层：指挥 / 医疗 / 生存核心
1. 艏部观察与轻武器控制
2. 主舰桥
3. 医疗舱
4. 应急生命维持舱
5. 上部 Docking / EVA
6. 艉部武器控制
7. Secondary Control / Emergency Nav

上层中央构成 Citadel，舰桥、医疗、应急 LIFE、备用操舰相邻但不共舱。

### 中层：生产 / 仓储 / 工程 / 物流
8. 前军械库
9. Cargo A（72 crates）
10. 制造区 A
11. 中央物流/快速库存
12. 工程控制
13. 主反应堆舱
14. 制造区 B / Deconstructor
15. Cargo B（60 crates）
16. 后军械库
17. 发动机控制

### 下层：压载 / 深层库存 / EVA
18. 前压载 A
19. 前压载 B
20. Cargo C Secure（60 crates）
21. 下部武器区
22. 中压载
23. 下部 EVA
24. 后压载 A
25. 后压载 B
26. 主发动机舱

## 2. 货运与库存

- Cargo A：72 crates，靠近主要 docking，负责采购大宗货箱
- Cargo B：60 crates，靠近后部物流/工程
- Cargo C：60 crates，深层安全区，优先任务货/稀有物资/长期库存

任一 cargo zone 失守，仍至少保留 120 crates。

固定储物：
- 制造/材料：350+
- 工程/燃料：175+
- 医疗：210+
- 通用：105+
- 军械：140+
- 损管缓存：70+
总计 >=1050 slots。

## 3. 电力

物理上至少三处配电区：
- Forward/LIFE-A
- Core/LIFE-B + Utility
- Aft/PROP + Emergency

6 batteries：
- 2 前
- 2 中央
- 2 后

原则：
- 主舰桥、主氧和一半 sump 走 LIFE-A
- Secondary Control、另一台氧和另一半 sump 走 LIFE-B
- EMERGENCY BUS 可人工 tie 到任一 LIFE
- 双发动机分别挂不同末端配电组
- WEAPON 由独立 supercapacitor 分区吸收峰值

## 4. 氧气 / 排水

- 2 个独立 Oxygen Generator，不同物理舱、不同 LIFE bus
- 各自足以维持核心半舰
- 核心舱都拥有局部 sump
- 大型货舱每区独立 detector+pump
- 4–5 个 ballast/trim zone，不允许单一巨大 ballast
- 两个 EVA 自带独立排水

## 5. 损管

3 个 damage-control station：
- Forward DC：舰艏/前 cargo/前军械
- Core DC：舰桥/医疗/工程
- Aft DC：发动机/后 cargo/后军械

每站：
- 焊接工具/燃料
- 扳手/螺丝刀
- 氧气/潜水服就近
- 灭火器
- 少量常用备件

## 6. EVA / 人员通路

- >=12 suits
- >=6 oxygen shelves
- 上、下两个独立 EVA
- 至少两条完全独立垂直交通路线
- 主纵向通道不经过 Cargo C、Ballast 或 Reactor
- 货柜不能侵占 waypoint / 维修站位

## 7. 火力

7–10 weapon stations：
- 常规炮形成主要覆盖
- 2 个高价值重武器位
- 重武器与普通炮弹药分开
- 前后军械库分别储存，不形成 ammo single point
- 武器峰值不能拖黑 LIFE

## 8. 生存验收设计目标

仍应可返航或保持核心控制：
- 主舰桥 + Cargo A 同时失守
- 一台氧气机 + 一条 LIFE bus 失效
- 一台发动机 + 后军械区损坏
- 前半舰大面积进水
- 主配电局部火灾损失一组 junction
- 反应堆暂时离线，由 6 battery 维持核心抢修窗口

## 9. 不采用

- 双反应堆常态并联
- 自动全舰封门
- 内部电梯作为唯一通路
- 2 艘附属艇
- 大量自动炮
- 复杂多模式电网
