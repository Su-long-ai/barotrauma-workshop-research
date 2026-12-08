# B0 玩家可见简体中文：当前证据

## Scope

只审计现行唯一私人合集 B0，游戏 1.15.34.1，源配置 SHA-256 3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad。读取 15 个公开工坊下载、Vanilla 定义、同版六个自制支持的冻结 Git 源及独立专服记录；未读取玩家偏好或存档。没有改变 Steam、真实原生预设、启用列表或玩家游戏。

## Current decision

维持 B0。**有两个确切残留：LuaCs 的三个 C# 策略下拉标签回落英文；BetterHealthUI 首次公告的简中语言标识写错。两个最小候选已只读复验，均未应用。** 其余重点入口有键或源字段证据，但未验玩家客户端画面。不要把 309/309 或 54/54 解读为所有界面没有英文或行为已通过。

| 玩家路径 | B0 查证 | 未证明 |
|---|---|---|
| Mods 设置 → LuaCs 分类、C# 策略、缓存与重置 | LuaCs 1.0.122 原包声明 22 个英文显示键；同版 LuaCs-only 支持 22/22，含分类、名称、提示、入口及重置。不依赖旧 Shadow Culling 支持。[官方 Config Service](https://luatrauma.github.io/Luatrauma.Docs/common/development/config-service/#part-b-define-localizationuser-display-texts) 区分设置值与显示键。 | 另有 3 个实际策略标签通过独立的显示名查找，目前词条不存在，故分别回落 Disabled / Prompt / Enabled；纯文本候选补上。其余动态枚举、其他模组设置页和最终画面未穷尽。 |
| Kubek → 设置、采矿、医护 | 3.5.6 声明的九份 English 共309个唯一键，已覆盖309/309；设置的实际源码使用 TextManager，采矿命令、提示、教程和假肢/医护类设置都有键。品牌和日志不算缺译。 | 未运行单人 GUI，未穷尽所有动态回退。[医护专服探针](../collection/B0-medic-inconclusive.json)未证明指定医护给药；也没实际下令验证采矿反馈或回舱。 |
| BetterHealthUI → 面板/回主菜单提示 | 2.3.0.2 的54个常规英文键全覆盖：社区52＋项目已有2。 | 未验 HUD 渲染、交互和推荐治疗行为。 |
| BetterHealthUI → 未读公告弹窗 | 社区文件在B0固定顺序排第13，根包第14；客户端插件只选择第一个匹配文件。前者7条公告的标题及正文共14字段，用的都是 SimplifiedChinese；游戏语言值 Simplified Chinese 含空格。插件按不区分大小写但保留空格的字典查找，落到 English。最小更正后可选中14个原有简中字段，公告 ID、内容和其他语言不变。 | 仅影响公告被触发且还未标记已读时；未打开客户端。根包另有4条当前英文/俄文公告，本来就不在首选文件里，不随这个语言标记修正混入。 |
| 选艇/购艇 → D-15、Bastion | D-15 真实文件名含“歼星舰”，简介105个汉字、未见长度至少3的英文词，另有211键简中。Bastion 保留原作代号，但简介27个汉字、未见长度至少3的英文词，204 个船舱键中英齐备。引擎先查文本名/说明，缺失才用 [原文件字段](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Map/SubmarineInfo.cs#L423-L429)。 | 双舰专服的实际Unicode名称不等于选艇界面验收。不能说所有船内屏幕/纹理皆中文；不因代号而改舰船或存档身份。 |
| T.S.M 任务板、简报、梦境 | 3个已声明任务XML中观察到89个任务定义。定向验证的 tsmmission_origin2、tsmmission_origin4 和候选 tsmmission11_easy，标题及描述均有简中。T.S.M 3,189个英语唯一键经本组活跃文本和原版对照后剩 slideshowtext5/6 两键；现行梦境实际引用 tsm_nightmare1…6，六个均有简中。这两个孤立英语键不是可见漏译。 | 未穷尽通知、剧情动态分支或89个任务实跑。 |
| 制造、残骸/信标 | BetterFabricatorUI 自带英/简中各2个对应键。New Wrecks 与 ADV 的已有中文运行支持均有专服钩子；曾实证一个回合补上 ADV 标签。 | 不推导所有地图与所有位置都翻译；未做HUD、画面及键位验收。 |

## Completed this round

- 确认 BetterHealthUI 公告的加载源和语言查找与普通 Text 不同：根插件只给客户端加载；Windows DLL 的 CodeView 与供应包 portable PDB 匹配，PDB 中存在与公告 C# 源相同的 SHA-256。未上传 C# 源代码或任何第三方模组资产。
- LuaCs 1.0.122 编译件的 Windows Client PDB 与 DLL 的 CodeView 匹配，同时命中官方 SettingList.cs 的源摘要。三种未翻译的配置显示选项明确区分取键与保留原值。新增[独立只含 XML 的三键候选](support/QYZ_LuaCs_Policy_Options_CN_1.0.122/filelist.xml)，实际 15 公共＋6支持＋原版的已声明文本里无同名三键。不含脚本、配置内容或实际权限更改。
- 制作[最小别名检查/私域生成器](../../../scripts/stage_b0_bhu_announcement_language.py)：只加14个空格，字节和语义双验。不复制、提交或上传第三方公告 XML；不改工坊原包、B0 顺序、安装目录或已读记录。
- 真机 Windows 3.11.9 只读检查通过。源 SHA-256 cedc70b96b56d0ea8c65ca926ebacd54b65ac291cc9bdb1a7e40df9f43e5743a，修正预期字节 SHA-256 935f7ab035d41d5cc749d011ed8debbd313afbc770402aa8e18d912b67334e62；未在玩家机器生成文件。

## Evidence

- [脱敏机器证据](B0_LANGUAGE_EVIDENCE.json)；[B0 交付与精确开局证据](../collection/README.md)单独维护。
- 官方： [LanguageIdentifier 与 TextPack](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Text/TextPack.cs#L10-L41)、[Identifier 返回原值](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Libraries/BarotraumaLibs/BarotraumaCore/Utils/Identifier.cs#L21-L31)、[Core 后按 Regular 顺序遍历](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/ContentManagement/ContentPackageManager.cs#L67-L88)、[任务名/说明回退](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Events/Missions/MissionPrefab.cs#L376-L395)。
- [重现方法与下一次 GUI 的最小路径](README.md)。

## Blockers

GUI 未运行。别名修正不随当前 B0 发布，不建议因首次公告另建合集或让原生预设失配。真实客户端启动→模组设置→医疗面板→一次实采矿/施药→任务简报仍待单独验。不把已读过或未打开的弹窗当实测。

## Next actions

1. 仅在用户允许的隔离客户端与新临时档，对比未读弹窗的原始/修正路径和其他语言不变。不重置用户自身已读列表。
2. 优先复用正确的22/309/54键。关注动态枚举、医护真实行为、采矿反馈与低分辨率截断，不为注释、调试、目录名或品牌补译。
3. B0 当前发布不变。未来如获授权，可向社区语言包维护者递交只改语言属性的最小 diff，或通过后继组合的真实门禁再考虑替换。

## Changed files

本路线状态、脱敏证据、一个静态校验/生成器、十三项合成用例。没有更改发布配置、订阅、游戏或其现有文件。

独立研究后继：[在原两份自有支持里升级、真实 DLL 复验、仍未部署](upgrade/STATE.md)。这一候选不改变上述 B0 事实。
