# Codex Agent 生成映射（V0.2.0）

Codex 自定义 Agent 采用 `~/.codex/agents/<name>.toml`。本文件记录公共逻辑角色到 Codex 文件的正式映射。

## 安装范围

- 三个真实候选实例：`pm_master`、`pm_review`、`pm_knowledge`。
- 四个逻辑角色（规划、需求、设计、验收）继续通过 `pm-master` 在同一会话内按阶段加载对应 Skill，不安装独立 TOML。

原因：需求/设计/验收涉及单写者与顺序门禁，默认并行反而增加冲突；规划和资料分析可在需要时由主 Agent 临时委派通用 explorer/worker，而不固化成独立实例。

V0.2.0 在既有 `pm_master` 中增加 L1/L2 调度字段、能力矩阵引用与交接确认，不新增独立 AI Agent；Codex 真实 Agent 实例仍为上述三个。

## 文件映射

| 公共角色 | Codex 文件 | 形态 |
| :--- | :--- | :--- |
| 产品经理主 Agent | `pm_master.toml` | primary / orchestrator |
| 产品评审 Agent | `pm_review.toml` | real_subagent，默认只读 |
| 知识管理 Agent | `pm_knowledge.toml` | real_subagent 候选，检索与核查 |
| 规划/需求/设计/验收 | 无独立 TOML | pm-master 的 role_switch + Skill 加载 |

## 权限原则

- 子 Agent 继承父会话 sandbox、approval、provider 与 MCP；TOML 只能减少 feature/skill 能力，不能覆盖父会话权限。
- `pm_review` 通过行为约束保持只读，不声称独立只读沙箱。
- `pm_knowledge` 仅在用户明确授权的知识任务中使用；不得把检索候选写成已确认事实。
- 不配置模型/推理强度覆盖，默认继承父会话。
- 已用 `codex --strict-config exec` 确认自定义 Agent 配置不会触发未知配置字段错误；该检查不等同于新会话 UI 发现检查。
