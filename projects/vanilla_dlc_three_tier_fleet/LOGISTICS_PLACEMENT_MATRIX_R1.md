# QYZ 三舰物流 / 冗余设备摆位矩阵 R1

状态：DESIGN_ONLY / OWNER_REVIEW_PENDING

## 1. Cargo ULD 摆位

共同规则：
- ULD 沿外侧舱壁排列，中央保留连续 AI/人员通道；
- 不遮挡门、梯、泵、探测器、Junction、维修站位；
- 每个 Cargo zone 至少有一个独立灭火点和局部 sump；
- 高危货箱不默认放进 Citadel 邻舱；
- 装卸路径尽量直达 docking/主通道，不穿 Reactor/Medbay。

### QYZ-I
- Cargo A: 5 ULD = 60 crates
  - 左舷/上侧 3
  - 右舷/下侧 2
  - 中央单通道
- Cargo B: 同样 5 ULD
- 两区之间一扇真实水密门
- 每区至少 1 个 Medium/Large cabinet 用作拆箱后的常用库存

### QYZ-II
- Cargo A: 6 ULD = 72 crates
  - 主要装卸区，离上部 docking 最近
- Cargo B: 5 ULD = 60 crates
  - 与 Fabrication B / Deconstructor 最近
- Cargo C Secure: 5 ULD = 60 crates
  - 深层安全库存/任务货

### QYZ-III
四区均为 6 ULD = 72 crates：
- Forward Cargo
- Central Cargo
- Aft Cargo
- Secure Cargo

至少两个货区使用不同主要装卸路线，避免一个 docking/通路损坏后所有货物都无法搬运。

---

## 2. Fixed Storage 摆位

### QYZ-I >=650 slots

- Fabrication: 6 Large Steel Cabinet = 210
- Engineering: 3 Large Steel Cabinet = 105
- Medical: 4 Medicine Cabinet = 140
- Crew/general: 2 Large Steel Cabinet = 70
- Armory/general weapons storage: 2 Large Steel Cabinet = 70
- Quick DC: 至少 55 slots，拆成前后两处

### QYZ-II >=1050 slots

- Fabrication A/B: 10 Large Steel Cabinet = 350
- Engineering/fuel: 5 Large Steel Cabinet = 175
- Medical: 6 Medicine Cabinet = 210
- Crew/general: 3 Large Steel Cabinet = 105
- Armory: 4 Large Steel Cabinet = 140
- DC caches: >=70

### QYZ-III >=1600 slots

- Fabrication/materials: 15 Large Steel Cabinet = 525
- Engineering/fuel: 8 Large Steel Cabinet = 280
- Medical: 8 Medicine Cabinet = 280
- Crew/general: 4 Large Steel Cabinet = 140
- Armory: 7 Large Steel Cabinet = 245
- DC caches: >=130

这些是最低目标。若 DLC 中存在更适合的大容量官方容器，可在不增加维护复杂度的前提下替换，但不使用自定义超容量容器作弊。

---

## 3. Battery 物理位置

### QYZ-I / 4
- Reactor Battery compartment: 2
- Emergency LIFE: 1
- Aft Engineering / propulsion distribution: 1

规则：Reactor compartment 被完全摧毁时仍有 2 组 Battery 不在同舱。

### QYZ-II / 6
- Forward DC / LIFE-A zone: 2
- Core Engineering / LIFE-B zone: 2
- Aft Propulsion / Emergency zone: 2

规则：任一物理区完全损失，仍剩 4/6 Battery。

### QYZ-III / 8
- Forward LIFE: 2
- Core Engineering: 2
- Aft Propulsion: 2
- Emergency Battery compartment: 2

规则：任一物理区完全损失，仍剩 6/8 Battery。

---

## 4. Oxygen Generator 位置

### QYZ-I
- Main Oxygen: Crew Supplies / central
- Emergency Oxygen: Emergency LIFE
- 不同舱、不同 LIFE bus

### QYZ-II
- Forward/Core Oxygen: Emergency LIFE / command core
- Aft Oxygen: Propulsion/Aft utility side
- 两台各自覆盖核心半舰并允许有限 cross-feed

### QYZ-III
- Forward/Core Main Oxygen
- Aft Main Oxygen
- Emergency LIFE Oxygen
- 三台三舱
- Emergency unit 只保证核心区，不追求全舰满供氧

---

## 5. Navigation / Control

### QYZ-I
- Main Nav: Bridge
- Backup Nav: Engineering Control

### QYZ-II
- Main Nav: Bridge
- Backup Nav: Secondary Control
- Emergency steering commands可从备用控制室发送到 propulsion/ballast

### QYZ-III
- Main Nav: Bridge
- Main CIC: 监控与战斗态势
- Secondary CIC: Backup Nav + emergency steering + LIFE 状态

禁止：
- Backup Nav 和 Main Nav 共一舱
- 两套 Nav 共享唯一末端 Junction

---

## 6. Junction / Power Domain 物理分布

### QYZ-I
- LIFE-A: Engineering Control
- LIFE-B/Emergency: Emergency LIFE
- PROP: Aft Engineering
- WEAPON: Fore/Aft armory split

### QYZ-II
- Forward LIFE-A distribution
- Core LIFE-B/Utility distribution
- Aft PROP/Emergency distribution
- Weapon distribution 前/后分开

### QYZ-III
至少四域：
- Command/LIFE-A
- Core/LIFE-B + Utility
- Aft/PROP
- Weapon/Auxiliary

每域的 Junction 不集中成一个“炸一个全没”的大墙。

---

## 7. Ammo 物流

### QYZ-I
- 前后至少两个独立 ammo group
- 每个炮组本地有 loader/ammo shelf
- 不建立全舰唯一弹药库

### QYZ-II
- Fore Armory
- Aft Armory
- Lower Weapon reserve
- 重武器弹药独立于普通 coilgun ammo

### QYZ-III
- Fore Armory
- Aft Armory
- Lower Weapon Bay
- Isolated Heavy Magazine
- 特殊鱼雷/高爆弹药与 Reactor/Medbay/CIC 分离

---

## 8. Fire / Damage-Control 设备

### QYZ-I
- 2 DC stations
- >=8 extinguisher points

### QYZ-II
- 3 DC stations
- >=12 extinguisher points

### QYZ-III
- 4 DC stations
- >=16 extinguisher points

灭火器/焊接工具不集中在同一舱。
