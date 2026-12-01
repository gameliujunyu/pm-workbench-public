# PM Workbench

面向产品经理和产品团队的 AI 产研工作台。它提供需求分析、原型设计、开发交接和验收所需的规则、技能、模板与校验脚本。Codex 和 Antigravity 使用同一套产研规则。

## 选一种方式开始

需要 Git 和 Python 3.10+。先克隆源码：

```sh
git clone https://github.com/gameliujunyu/pm-workbench-public.git
cd pm-workbench-public
```

也可以下载 ZIP 并解压后从源码目录运行。若 PowerShell 中的 Python 命令为 `py`，将下方 `python3` 换成 `py -3`。

### Codex

1. 在源码目录运行 `python3 adapters/codex/install.py "/你的产品工作区"`。脚本向该工作区安装九个 Skills 和三个 Agent 定义。
2. 将命令输出的入口说明加入该工作区的 `AGENTS.md`，保留原有项目规则。
3. 在 Codex 打开工作区并新建会话。也可以直接贴出源码目录的 `AGENTS.md` 绝对路径，让 Codex 按需读取规则和技能。

[Codex 适配说明](adapters/codex/README.md)

### Antigravity

1. 在源码目录运行 `python3 adapters/antigravity/sync_plugin.py --check`。
2. 运行 `python3 adapters/antigravity/sync_plugin.py --install`。
3. 在 Antigravity 中启用 PM Workbench，打开产品工作区并新建会话。

[Antigravity 适配说明](adapters/antigravity/README.md)

### 用一个需求试跑

在单独的练习目录中对助手说：

> 请使用 PM Workbench，在我授权的练习目录发起一个内部工单登记需求。先进入需求分析，列出待我确认的业务规则，然后停在需求评审。原型和后续交接等我批准后再开始。

需求工作区用于存放 `requirement.md`、`PRD.md` 和 `status.md` 等成果。工作台源码目录用于存放通用能力。阶段切换前应验证状态、审批与成果版本。

## 可选能力

| 需要 | 从哪里开始 |
| --- | --- |
| 需求、设计、开发交接与验收 | [使用手册](docs/USAGE.md) · [生命周期](workflows/lifecycle.md) · [产物模板](templates/artifacts/) |
| 可编辑的 Word、Excel、PowerPoint 模板 | [办公模板和虚构工单示例](templates/office/README.md) |
| Obsidian 知识管理 | [知识规范和本地配置](standards/knowledge/README.md) |
| Figma 原型写入 | [产品绑定、文件身份和授权](standards/product-config-contract.md) |
| AI 实验、模型评测和云端计算 | [AI 能力规范](standards/ai/README.md) · [实验模板](templates/ai/README.md) |

仅使用需求流程、Markdown 模板和校验器时，Python 标准库即可。Obsidian、Figma 和云端服务各自需要客户端能力及用户授权。

## 运行检查

```sh
python3 -m unittest discover -s tests
python3 adapters/antigravity/sync_plugin.py --check
```

核心流程沿用 V0.2.0。版本变化见 [CHANGELOG.md](CHANGELOG.md)。

## 许可证

[MIT](LICENSE)。允许使用、修改、分发和商用，分发时须保留版权与许可声明。
