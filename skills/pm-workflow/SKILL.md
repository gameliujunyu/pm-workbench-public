---
name: pm-workflow
description: AI 产品研发流程总入口。判断大模块还是单功能、创建任务目录、按状态推进生命周期。触发词：按产品流程、产品研发流程、需求流程、开始需求、产品流程开始、大模块需求、单功能迭代、新需求、产品侧开始。
---

# PM Workflow · 产品研发流程入口

VERSION=0.1.0

这是 AI 产研流程的统一入口。用户说「按产品流程开始」或类似表述时即触发。

## 第一步：加载体系规则

先读取 PM Workbench 公共仓库的核心文件（按顺序，仓库根路径为 `PM_WORKBENCH_ROOT/`，若当前工具未自动解析相对路径，请直接使用绝对路径读取）：

1. `README.md` — 总览、目录边界与公共库约定
2. `workflows/lifecycle.md` — 阶段、输入输出、组织评审
3. `workflows/states.md` — 状态机、阻塞与退回规则
4. `standards/terminology.md` — 统一术语

公共仓库位置：`PM_WORKBENCH_ROOT/`（注意：`docs/baseline/` 为只读历史基线，禁止作为正式技能或规则加载）。

路径失效时，请用户提供 `pm-workbench` 的实际位置。不要假定聊天记忆已同步。

## 第二步：判断工作范围

根据用户描述判断任务类型：

- **大模块建设**：项目初期建设一个业务模块，或已有产品新增完整模块。额外读取 `workflows/module-discovery.md`。按「模块需求分析 → 模块 PRD → 产品方案设计与评审 → Figma 原型 → 一致性审查 → 验收清单 → 定稿」推进。
- **单功能点迭代**：已有产品的边界清楚的改动。按「需求分析 → 功能 PRD → 增量原型 → 一致性审查 → 验收清单 → 定稿」推进。

不确定时，只问：「这是新模块建设，还是已有功能的迭代？」新对话或新需求不等于新项目。已有产品新增完整模块也走大模块线。

## 第三步：创建任务目录

在用户指定的可写**产品工作区**下创建任务结构（严禁写入 `PM_WORKBENCH_ROOT/` 公共仓库或 `docs/baseline/`）。产品侧模板：

```
tasks/REQ-XXX/        或  modules/MOD-XXX/
  status.md           状态记录（入口文件）
  requirement.md      需求记录与评审
  PRD.md              正式产品需求文档
  design.md           设计说明与 Figma 索引
  prd-prototype-review.md  一致性审查
  product-acceptance.md    产品验收清单
  evidence/           截图、回读记录
```

编号在项目内唯一。`status.md` 必须严格遵循 `PM_WORKBENCH_ROOT/standards/status-contract.md` 与 `PM_WORKBENCH_ROOT/templates/artifacts/status-template.md` 写入：`任务编号`、`当前阶段`、`门禁状态`、`待确认事项`（仅记录待决数量与状态，不重复维护业务规则正文）、`成果版本`、`人工审批记录` 与 `阶段变更记录`。不提前建未到达阶段的文件。

## 第四步：按阶段推进（先门禁校验，后进入下一阶段）

每个阶段先检查 `status.md` 确认当前状态、输入文件版本及人工评审结论，并运行 `PM_WORKBENCH_ROOT/tools/workflow/check_stage_gate.py` 执行辅助准入校验。**仅在校验返回 `ALLOW`（已获人工门禁通过）后**，才更新状态并调用下一阶段技能：

| 阶段 | 调用技能 | 详细规范（位于 `PM_WORKBENCH_ROOT/`） |
|---|---|---|
| 需求分析中 | `pm-requirement-analysis` | 读取 `skills/pm-requirement-analysis/SKILL.md`、`standards/business-rule-contract.md` 与 `templates/artifacts/requirement/specification.md`（提交评审前须通过 `tools/workflow/check_requirement_consistency.py`） |
| 设计中 | `pm-prototype-design` | 读取 `skills/pm-prototype-design/SKILL.md` 与 `templates/artifacts/design/specification.md` |
| 设计定稿前 | `pm-prd-prototype-review` | 读取 `templates/artifacts/design/prd-prototype-review.md` |
| 产品验收 | 手动评审验收清单 | 读取 `templates/artifacts/requirement/gate.md` 对应条款 |

用户可随时说「暂停」或「回到某阶段」。恢复时先读取 status.md 和已有产物，不依赖聊天记忆。

## 产品经理的默认范围

- 默认只做到产品侧材料定稿（PRD + 原型 + 一致性审查 + 验收清单）。
- 不要求用户提供业务代码，不自动介入研发。
- 用户明确要求时才进入开发交接和测试验证。
- 每次更新 status.md。用户说「继续」时先读状态。

## Figma 相关

- **前置前提**：仅当任务已通过需求门禁、正式处于「设计中」阶段（准入为 `ALLOW`）时，才可调用 `figma-ui-mcp` 或读取设计风格基准。
- 原型设计时调用 `figma-ui-mcp`，使用前核对连接和目标文件。
- 新项目采用统一设计风格（见 `standards/new-project-design-style.md`）；已有项目参考历史链接。
- **工具降级边界**：仅在「设计中」准入已通过的前提下，连接失败时记录原因并将文字草图标为临时交付（不记作已出图）；**严禁**在未通过需求门禁时以工具降级为由输出下一阶段文字草图或 HTML 原型绕过门禁。

## 当前限制

- 本版为第一版骨架，不包含 Schema、Validator、自动 Agent 调度或发布自动化。
- 产物由人或 AI 助手按 Markdown 规范读写，负责人手动评审。
- 共用规则在 `PM_WORKBENCH_ROOT/` 维护；各项目记录采用的版本号。
- 跨工具工具调用映射与降级策略参见 `adapters/codex/README.md` 与 `adapters/antigravity/README.md`。
