# 复验 B0 中文与 BetterHealthUI 公告

[当前结论与限制](STATE.md) · [机器证据](B0_LANGUAGE_EVIDENCE.json)

## 重现公告查找错误

1. 使用 B0 现有 BetterHealthUI 社区汉化 1.0.3 **自己已合法取得的** Announcements/Announcements.xml，不拿较新的根插件公告文件。B0 固定顺序先选择社区版。
2. 工具默认只读：复现插件的大小写不敏感、空格保留查找。原14字段落到英文，修正别名后同字段命中原简中；英语、俄语和未知语言回退不变。
3. 如确需审查文件，在 POSIX 所有者单独可写可读的私人目录中给出不存在的新子目录作为 --stage。此步骤只生成文件，不被游戏加载；Windows 仅支持只读核验，因为本工具不判断 DACL。

```sh
python scripts/stage_b0_bhu_announcement_language.py --source '/private/source/Announcements.xml'
python -m unittest discover -s scripts/tests -p test_stage_b0_bhu_announcement_language.py -v
```

提供方变更或原始字节漂移就停止。没有重新发布公告或翻译，不要拿输出覆盖已有 Steam 下载或玩家的游戏目录。

## 日后允许 GUI 时的最短路径

- 简中客户端正常导入后用冻结 B0，核对「Mods → LuaCs」分类、C#策略选项与重置提示。不用全体键数代替下拉显示。
- 在获准的隔离客户端、独立用户数据的未读公告状态对比首次弹窗，保持公告 ID 与其他语言选项。不删除玩家读过的列表。
- 同一测试档看医疗面板设置、让船员执行一次采矿单、查看一条 T.S.M 简报，检查反馈、可读性、截断。医护显示与船员实际施药分记两条，不触碰原玩家会话。
