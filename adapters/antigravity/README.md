# Antigravity 适配

从 PM Workbench 源码目录执行：

```sh
python3 adapters/antigravity/sync_plugin.py --check
python3 adapters/antigravity/sync_plugin.py --install
```

默认目标为 `~/.gemini/config/plugins/pm-workbench`。`--target "/插件目标目录"` 用于安装路径不同的环境，也可在临时目录验证包。首次安装会检查目标是否已存在。对已识别的 PM Workbench 安装使用 `--update` 重建插件目录，使用 `--uninstall` 移除它。升级前先检查是否有需要保留的本地修改。

在 Antigravity 中启用插件，然后在产品工作区开启新会话。测试时验证入口发现、技能加载和实际调用。`--check` 校验插件源文件。

## 规则加载适配

安装时记录克隆目录的绝对路径。插件包含九个 Skills 和七个 Agent 定义，并通过克隆目录引用共享规则、标准和模板。移动克隆目录后运行 `--update`。

默认调度入口是 `pm-master`。两端共享 [角色契约](../../agents/_shared/pm-workbench-role-contract.md) 和 [交接契约](../../agents/_shared/handoff-envelope.md)。
