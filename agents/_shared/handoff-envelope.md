# PM Workbench Agent 标准交接包

版本：V0.2.0｜状态：正式配置

本文件定义所有角色之间、Subagent 与主 Agent 之间的统一交接结构。详细约束见 `pm-workbench-role-contract.md` 第 7 节。

## 必填字段

| 字段 | 含义 |
| :--- | :--- |
| `task_id` | `REQ-xxx`、`MOD-xxx`、`AG-05.9.x` 或 `N/A` |
| `client_from` | 交接发起端：`Codex` / `Antigravity` / `manual` / `N/A` |
| `client_to` | 目标接收端；未确认接收时不得标记完成 |
| `handoff_reason` | 交接原因，如客户端切换、只读复核、写入权转移 |
| `resume_instruction` | 接收端可独立恢复的最小指令 |
| `product_workspace` | 授权产品工作区绝对路径；没有时写 `N/A` |
| `operation_type` | 阶段内迭代 / 进入下一阶段 / 返回上游 / 独立任务 |
| `target_stage` | 生命周期阶段或 `不适用` |
| `role` | 当前逻辑角色 |
| `execution_mode` | `primary` / `role_switch` / `real_subagent` |
| `skills_loaded` | 实际加载的 Skills 名称 |
| `validators_run` | 实际运行的校验器及结果 |
| `decision_gate` | `ALLOW` / `BLOCK` / `INVALID` / `CONFIRM_REQUIRED` / `NOT_APPLICABLE` |
| `input_artifacts` | 输入路径、版本、SHA-256 |
| `outputs` | 输出路径、版本、SHA-256；没有文件时写 `N/A` |
| `evidence` | 工具回读、校验输出、节点 ID 或日志路径 |
| `confirmed` | 来自用户/正式文档/可信回读的已确认事实 |
| `suggestions` | AI 建议，未确认 |
| `open_questions` | 待人工决策事项 |
| `blockers` | 失败、权限、工具或证据缺口 |
| `verification_level` | `planned` / `executed` / `static` / `simulated` / `runtime` |
| `human_approval_required` | 是否必须等待人工确认 |

## 回传规则

1. 先报告阻塞和待确认项，再报告成果；不得把建议写成确认事实。
2. 交接必须明确任务目标、输入版本、关键文件摘要、适用门禁、当前结论、待决事项、执行范围及写入权限。
3. 文件成果必须给绝对路径、版本和 SHA-256；无法计算时说明原因。
4. 没有运行校验器不得填写校验通过；没有实际客户端运行不得写 `runtime`。
5. 真实 Subagent 回传摘要后，主 Agent 必须回读落盘文件才能推进门禁。
6. 接收端必须先核实关键输入和适用门禁再接续；写权限转移时，原执行端停止写入，目标端明确确认接收。
7. 没有实际接收证据时，`client_to` 只能表示目标计划，交接状态不得标记为完成。
