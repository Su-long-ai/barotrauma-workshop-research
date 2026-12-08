# 同两份自有支持的中文升级候选

[状态和边界](STATE.md) · [真实 DLL 脱敏证据](RECEIPT.json)。这是独立候选，不是新的合集，也不是安装命令。

- [LuaCs Settings CN](QYZ_LuaCs_Settings_CN_1.0/filelist.xml)：只有文本，22＋3。原序列化值不变。
- [BetterHealthUI CN Delta](QYZ_BetterHealthUI_CN_Delta_2.3.0.2/filelist.xml)：原两键外，Windows 客户端兼容处理的是公告查找调用的参数；返回仍由原作者的 resolver 负责，不带原公告。未知版本/平台或没有有效旧别名时保持原样；已有正规简中值时不覆盖。

```sh
python scripts/verify_b0_same_support_locale_upgrade.py
python -m unittest discover -s scripts/tests -p test_b0_same_support_locale_upgrade.py
```

需要重现真实 Windows DLL 测试时，在独立工作目录使用探针项目和本机合法安装的原版 Windows 客户端程序集、原始公开 Workshop LuaCs/BHU 文件。用 .NET SDK 10 构建探针，并在不同进程各执行 present 与 late，参数依次是模式、合法游戏程序集目录、原装 BetterHealthUI Windows Client DLL、原社区汉化公告 XML。探针锁原装 DLL 和公告原始 SHA；调用只是公告读入和解析纯函数，不启动游戏或读玩家设置。构建参数 B0GameRoot、B0LuaCsRoot 从用户已授权的原始路径传入；不要把相关原包放进仓库。

这证明真实解析器和两个载入顺序、卸载恢复，不证明真实客户端 GUI、LuaCs 包加载时序或其他场景已通过。
