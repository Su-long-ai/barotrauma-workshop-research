# QYZ 三舰武器覆盖 / 附属艇设计 R1

状态：DESIGN_ONLY / OWNER_REVIEW_PENDING

目标：三艘都明显强于官方同 Tier，但强度来自低盲区、弹药就近、供电隔离和重武器分工，不来自自动炮海。

---

## QYZ-I / 6 weapon stations

### 覆盖
- Top Fore: 1
- Top Mid: 1
- Top Aft: 1
- Bottom Fore: 1
- Bottom Mid: 1
- Bottom Aft: 1

默认仍以普通 Coilgun 为主。
Home & Harbor DLC 专属武器最多替换其中 1 个特色位，避免 T1 被稀有弹药/高耗电绑架。

### 弹药
- Fore Armory 负责前上/前下
- Lower Weapon 负责中下
- Aft Weapon 负责后上/后下
- 不建立唯一 ammo magazine

### 附属艇
- 无
- T1 的空间优先给 Cargo / LIFE / Damage Control

---

## QYZ-II / 8 weapon stations

目标固定为 8，不在 7–10 之间继续漂移。

### 覆盖
1. Top Fore light/medium
2. Top Mid Fore light/medium
3. Top Mid Aft heavy-capable
4. Top Aft light/medium
5. Bottom Fore heavy-capable
6. Bottom Mid Fore light/medium
7. Bottom Mid Aft light/medium
8. Bottom Aft light/medium

设计：
- 6 个常规持续火力位
- 2 个高价值重武器位
- 重武器优先用于大型/装甲目标
- 不让 DLC 特殊武器成为日常清小怪唯一手段

### 电力
- Forward weapon cap bank
- Mid/lower cap bank
- Aft weapon cap bank
- 至少 3 组物理分散的 supercapacitor 区

### 弹药
- Fore Armory
- Aft Armory
- Lower reserve
- 重武器 ammo 独立

### 附属艇
- **只预留 docking/interface 空间，不随 QYZ-II R1 配艇**
- 原因：
  - T2 的核心收益优先是 cargo / survivability / AI simplicity
  - 实际艇会增加 docking、waypoint、维护和性能负担
- 如果之后用户明确需要，可做 QYZ-IIA 变体

---

## QYZ-III / 12 weapon stations

目标固定为 12。

### 常规覆盖层（8）
1. Top Fore
2. Top Mid Fore
3. Top Mid
4. Top Aft
5. Bottom Fore
6. Bottom Mid Fore
7. Bottom Mid Aft
8. Bottom Aft

职责：
- swarm / crawler / mudraptor / 常规威胁
- 用常见弹药持续作战

### 重武器层（4）
9. Fore Heavy
10. Dorsal Heavy
11. Ventral Heavy
12. Aft / long-range special

可从 Home & Harbor 的大型鱼雷/能量武器中选择，但必须按实际 prefab、电力、弹药和几何验证后确定。

原则：
- 4 个重武器不会全部使用同一种稀有弹药
- 前后至少各有一个重武器能力
- 重武器丧失不影响 8 个常规炮位的基础防御圈

### 电力
- Forward caps
- Central caps
- Aft caps
- Heavy weapon dedicated cap group

Weapon domain 与 LIFE/Command 分离。

### 弹药
四区：
- Fore Armory
- Aft Armory
- Lower Weapon Reserve
- Isolated Heavy Magazine

任何一个 magazine 全毁，不应让 12 个 weapon stations 全部失去弹药。

---

# T3 附属艇决定

QYZ-III R1 **保留 1 艘小型救援/维修艇，而不是战斗无人机**。

原因：
- 对“生存”有直接全局收益：
  - 主舰某侧无法安全 EVA 时提供另一条外部维修路径
  - 可执行救人/接人
  - 可携带少量焊接/氧气/医疗
  - 主舰搁浅/局部严重破损时提供短距离机动能力
- 比纯战斗 drone 更符合用户当前“囤货 + 生存优先”
- 不要求主舰依赖它才能正常作战

限制：
- 1 艘上限
- 小型
- 无复杂无人控制逻辑
- 不承担主舰主要火力
- 不承担主舰唯一 docking
- 不把大量 cargo 转移到附属艇
- 若 ClientGate / AI / docking / performance 不佳，直接删除，不影响主舰完整性

推荐功能：
- 2–4 人短时容量
- 小型 battery
- oxygen
- one compact pump
- 1 个轻武器位或无武器
- 维修物资/医疗缓存
- 简单 nav + docking

这使 QYZ-III 更像“有救生/维修艇的移动基地”，而不是航母。
