# QYZ 舰系物理设计标准 R1

状态：PHYSICAL_DESIGN_IN_PROGRESS / NO_RUNTIME_TESTS

## 1. 游戏单位与米制

当前 Barotrauma 源码：
- `Physics.DisplayToRealWorldRatio = 1 / 100`
- 即 100 display/world units = 1 m。
- SubmarineInfo 展示尺寸时使用 `Dimensions * DisplayToRealWorldRatio`。

因此本项目物理蓝图同时记录：
- game/display units
- meters

## 2. 终局尺寸警告阈值（不是硬上限）

当前客户端源码对潜艇检查：
- width > 80 m
- OR height > 32 m

会产生 `TooLargeForEndGame` warning。

这只是编辑器/设计检查警告，可被 suppress；源码并未在这里禁止保存、加载或运行更大的潜艇。

因此：
- **80 m × 32 m 不是造船硬上限**
- 普通程序化关卡会根据主潜艇尺寸尽量调整主通道
- 真正风险主要是固定终局场景、路径生成失败概率、声呐有效前视距离、AI通勤和性能
- 社区存在 100 m 甚至 130 m+ 的可运行潜艇；要做到完整原版终局通关则必须额外实测 Endgame geometry

QYZ 不再把 80×32 当硬门，而改成：
- <=80×32：ENDGAME_SIZE_WARNING = PASS
- >80 或 >32：ENDGAME_SIZE_WARNING = WARN + 必须跑专门 Endgame Fit Gate
- 若目标仍是 0 Workshop 依赖完整通关，最终尺寸由真实终局几何测试决定，而不是由警告阈值直接决定。

## 3. 官方当前版本尺寸参考

当前 public Dedicated Server 提取的官方船：

| 船 | Tier | Class | units | meters |
|---|---:|---|---:|---:|
| Barsuk | 1 | Attack | 2894×979 | 28.94×9.79 |
| Camel | 1 | Transport | 4019×1569 | 40.19×15.69 |
| Herja | 2 | Attack | 4171×1488 | 41.71×14.88 |
| Humpback | 2 | Attack | 4662×1236 | 46.62×12.36 |
| R-29 | 2 | Transport | 5520×1437 | 55.20×14.37 |
| Kastrull | 3 | Attack | 5136×1650 | 51.36×16.50 |
| Typhon2 | 3 | Attack | 4700×1788 | 47.00×17.88 |
| Winterhalter | 3 | Scout | 4973×1787 | 49.73×17.87 |
| Berilia | 3 | Transport | 6727×2117 | 67.27×21.17 |

QYZ 可以明显大于同 Tier 官方船，但必须为 Cargo、生存、AI 路径提供实际价值。

## 4. 四舰物理包络锁定

| 舰型 | Width units | Height units | 实际米制 | 相对定位 |
|---|---:|---:|---:|---|
| QYZ-I | **4608** | **1536** | **46.08 × 15.36 m** | T1 大型囤货强舰 |
| QYZ-II | **5888** | **2048** | **58.88 × 20.48 m** | T2 大型巡洋舰 |
| QYZ-III | **6912** | **2560** | **69.12 × 25.60 m** | T3 移动基地旗舰 |
| QYZ-OMEGA | **TBD** | **TBD** | **重新进行超大舰物理设计** | 不再被 80×32 警告阈值强行截断 |

QYZ-OMEGA 将以系统需求、AI通勤、性能、声呐和 Endgame Fit Gate 共同决定最终尺寸；100 m+ 是允许的设计候选。

## 5. 物理设计原则

1. 外形包络是硬约束，后续设备不得撑破。
2. Hull rect、外壳、炮塔、Dock、附属艇接口均以同一坐标原点设计。
3. 主人员通道净高/净宽必须优先保证 AI。
4. Cargo ULD 不进入主通道净空。
5. 所有维修设备前保留工作净空。
6. 炮塔先锁 hardpoint 与射界，再摆装饰。
7. Ballast 面积先由所需浮力/姿态分区驱动，不按“剩下的地方”随便塞。
8. 物理设计完成前不运行新版本测试。

## 6. 设计状态分级

- SYSTEM_DESIGN_COMPLETE：系统、功能、冗余、容量完成。
- PHYSICAL_ENVELOPE_LOCKED：在 Endgame Fit / AI / 性能约束评估后，总尺寸/外轮廓包络/甲板层级锁定。
- PHYSICAL_LAYOUT_COMPLETE：舱室、通道、设备 envelope、炮位、Dock、Hull/Gap/Waypoint 坐标锁定。
- OWNER_REVIEW_READY：以上全部完成，才允许交给 owner 做“测试前验收”。
- OWNER_ACCEPTED：用户明确通过后才进入实装/测试。
