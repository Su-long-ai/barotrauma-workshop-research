# 超级潜艇与舰队 — 当前状态

更新时间：2026-12-08  
目标版本：Barotrauma 1.15.34.1

## 当前结果

舰队静态候选审计覆盖 2,601 艘解析到实际 .sub 实体的玩家潜艇候选。最终静态排名表包含 2,601 行；MAIN 9 艘，OPTIONAL 356 艘，HOLD 2,236 艘。MAIN 角色分布：ATTACK 2、BATTLESHIP 3、CARRIER 2、SUPPORT 2。该静态验证结果 pass=true、errors=[]。

## 与当前发布包的区别

当前一键发布默认 profile 纳入 7 艘玩家船；DTV-N 在 Workshop 下载后生成第 8 艘本地中文包。发布默认配置不等于完整 9 艘静态 MAIN 候选表，也不意味着 9 艘都已完成用户实际驾驶验收。

## 评价边界

- 以实际 .sub 解析为依据，区分玩家潜艇、AIControlled、OutpostModule。
- 统计炮塔、火力、装甲、速度、货舱、无人机/穿梭机、船员、自动化、制造与中文。
- 静态排名不能代替客户端加载、驾驶、武器覆盖、存档和性能验收。
- 中文证据与运行时证据必须关联当前 Workshop 版本和本地支持包。

## 当前缺口

1. 对当前发布默认舰队做精确版本加载和客户端驾驶验收。
2. 对 DTV-N 下载后生成的本地包进行 hash、依赖、中文和配置验证。
3. 将路线静态 MAIN 9 艘与发布默认 7 艘逐项映射，记录未纳入原因和晋级条件。
4. 持续检查与当前 EA、T.S.M、敌对生态组合的炮塔、弹药、制造链和性能匹配。

## 主要证据

- final_complete/FLEET_STATIC_MANIFEST_V3.md
- final_complete/FLEET_FINAL_VALIDATION_V1.json
- final_complete/FLEET_DEFAULT_MAIN_V3.csv
- final_complete/FLEET_OPTIONAL_V3.csv
- final_complete/FLEET_HOLD_V3.csv
- ../client_acceptance/NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.md
