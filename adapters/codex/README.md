# Codex 适配

## 安装到一个产品工作区

从 PM Workbench 源码目录运行：

```sh
python3 adapters/codex/install.py "/你的产品工作区"
```

安装器把九个技能复制到项目的 `.agents/skills/`，把 `pm_master`、`pm_review` 和 `pm_knowledge` 三个 Agent 定义写入 `.codex/agents/`。同名目标出现时安装中止。若要升级，先检查和迁移这些目录中原有的 PM Workbench 文件，再运行安装命令。

## 规则加载适配

将安装器打印的入口说明加入产品工作区的 `AGENTS.md`。保留克隆目录供 Skills 和 Agents 读取公共规则与模板。移动仓库后更新项目入口并重新安装 Agent 定义。启动新会话后，在独立测试工作区中验证技能发现和 Agent 调用。

Codex 与 Antigravity 可以分别承接同一需求。跨客户端写入须按 [交接契约](../../agents/_shared/handoff-envelope.md) 核对授权、最新产物和适用门禁。
