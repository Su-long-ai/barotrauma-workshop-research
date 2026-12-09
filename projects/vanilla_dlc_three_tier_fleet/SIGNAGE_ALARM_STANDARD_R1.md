# QYZ 舰系统一中文标识 / 报警 / 控制规范 R1

状态：DESIGN_ONLY / OWNER_REVIEW_PENDING

目标：三艘船升级后不需要重新学习操作逻辑。

## 1. 中文房间标识

统一命名：
- 舰桥
- 战情中心
- 医疗
- 应急生命维持
- 工程控制
- 反应堆
- 前货舱 / 中货舱 / 后货舱 / 安全货舱
- 制造
- 解构
- 前军械 / 后军械 / 重武器库
- 前损管 / 中损管 / 后损管
- 上气闸 / 下气闸
- 前压载 / 中压载 / 后压载

T1/T2 不存在的舱室不显示空标签。

## 2. 颜色/状态语义

不依赖复杂彩色装饰，但状态语义固定：
- NORMAL: 正常
- WARNING: 警告
- FLOOD: 进水
- FIRE: 火灾
- POWER: 电力异常
- OXYGEN: 氧气异常
- DOCK: 对接状态
- EMERGENCY: 应急模式

最终视觉颜色由 ClientGate 前美术阶段统一，不在设计阶段写死 RGB。

## 3. 舰桥控制顺序

三艘尽量保持：
1. 主导航/声呐
2. Dock/EVA 状态
3. LIFE 状态
4. Power 状态
5. Flood status
6. Weapon readiness
7. Emergency tie / backup control

控制台不因 Tier 升级改变基本左右顺序。

## 4. 报警层级

### Level 1 Local
本舱本地：
- water detector
- fire
- oxygen
- local power

必须能在中央逻辑失效时仍本地工作。

### Level 2 Zone
T2/T3：
- Forward
- Core
- Aft

### Level 3 Command
只汇总：
- 哪一区进水
- 哪一区火灾
- 哪个 LIFE bus 失效
- Reactor/Battery 状态
- Propulsion A/B
- Docking
- T3 可加 threat direction

中央面板只汇总，不直接成为所有泵/门/氧气的控制单点。

## 5. 应急控制

所有高级自动逻辑必须具备人工 fallback：
- airlock interlock 可 emergency override
- emergency bus tie 可人工操作
- backup nav 独立可用
- pumps 可本地人工开
- doors/hatches 失去信号逻辑后仍能手动处理
- weapon stations 保留人工控制

## 6. 储物标签

统一：
- 材料
- 工程
- 医疗
- 常规弹药
- 重武器弹药
- 氧气
- 潜水/EVA
- 损管
- 任务物资
- 安全库存

标签目的不是美化，而是减少玩家和 bot 的无意义找东西时间。

## 7. 家族一致性

QYZ-I 学会的这些操作必须能直接迁移到 II / III：
- 舰桥基本布局
- Dock 控制
- LIFE 告警
- Emergency tie
- 损管站标识
- Cargo 分类
- 上/下 EVA 逻辑

Tier 提升只增加更多 zone/status，不改变基础语义。
