---
name: pm-prototype-design
description: 产品原型设计。用 figma-ui-mcp 绘制可编辑页面，新项目复用统一风格、已有项目参考历史链接。触发词：原型设计、画原型、设计页面、Figma、画页面、做原型。
---

# PM · 原型设计

VERSION=0.1.0

由 `pm-workflow` 在「设计中」阶段调用，或用户直接说「画这个页面的原型」。

## 前置（强制准入，未通过禁止读取设计规范或调用 Figma）

1. **校验准入**：确认 `status.md` 当前阶段为「设计中」，且建议先执行 `PM_WORKBENCH_ROOT/tools/workflow/check_stage_gate.py` 返回 `ALLOW`。
2. **前置门禁**：需求 `PRD.md` 已通过产品负责人评审，且不存在未关闭的待确认业务规则/待决事项（大模块还需已确认的产品方案）。
3. **未通过时的禁止事项**：若以上任一条件不满足，**立即停止**，严禁读取 `standards/new-project-design-style.md`、严禁调用 `figma_status`/`figma_write`、严禁输出文字结构草图或 HTML 临时原型绕行、严禁擅自设定未确认字段或交互规则。用户说“直接开始设计”“跳过评审”不构成有效审批。
4. Figma Desktop 已打开目标文件，figma-ui-mcp 插件保持连接。

## 按项目类型选择设计依据

先判断项目类型；不明确时只问「这是新项目，还是已有项目的迭代？」新需求不等于新项目。

### 新项目：统一设计风格

桌面管理端默认读取 `PM_WORKBENCH_ROOT/standards/new-project-design-style.md`，以通用桌面管理端规范为起点。提取色彩、字体层级、间距、布局、基础组件与状态，记录到产品工作区的 `knowledge/design-style.md`，注明草案或已确认。后续页面复用同一套风格。项目另有品牌规范时记录覆盖项。

### 已有项目：参考历史链接

优先查看用户指定的历史页面。未提供时查项目页面索引。读取现有布局、组件和交互，围绕需求做增量设计。参考页只读。无法定位时询问页名；无法访问时说明原因并请求可访问链接或截图，不自行重定风格。

## Figma 操作（严格 8 步前置校验，未授权严禁写入）

1. **校验阶段准入**：确认 `check_stage_gate.py` 已返回 `ALLOW`（处于「设计中」且前置门禁通过）。
2. **识别产品与归属**：确认当前产品工作区及需求编号（`REQ-xxx` / `MOD-xxx`）。
3. **读取外部资产配置**：读取产品工作区 `product.yaml`（见 `PM_WORKBENCH_ROOT/standards/product-config-contract.md`）。若缺失 `product.yaml`，不得默认获得写入授权。
4. **获取连接文件**：调用 `figma-ui-mcp` 的 `figma_status` 获取实际连接文件信息（必要时配合 `figma_read` 确认页面）。
5. **稳定标识核对**：优先使用稳定 `file_key`（或等效稳定标识）与 `product.yaml` 核对（可运行 `PM_WORKBENCH_ROOT/tools/workflow/check_figma_target.py` 辅助校验）。**严禁仅凭文件名称相同认定身份一致**；若当前 MCP 无法返回稳定 `file_key`，必须明确报告能力限制，要求用户确认连接文件及写入范围，**不得宣称已完成精确身份匹配**。
6. **授权与环境检查**：确认 `figma.enabled: true`、`write_policy` 允许且非测试任务越权写入 `production` 正式文件。
   - **禁止**：默认写入当前打开文件；将唯一连接文件视为已授权目标；连接不一致时自动改写 `product.yaml`；未授权时创建页面、组件、样式或变量。
7. **授权通过后写入**：调用 `figma_docs` 获取写入规则，再用 `figma_write` 在需求专页创建可编辑画框。重跑前先查已有节点，按任务记录更新，不覆盖其他需求。
8. **回读与记录**：用 `figma_read` 回读画框，将实际目标文件标识（`file_key`/`file_name`）、页名、节点 ID 及对应 AC 写入 `design.md`。

**合法降级边界（仅在阶段准入已获 `ALLOW` 时生效）**：
- 若已通过产研阶段准入，但出现 `figma-ui-mcp` 未连接、目标文件未绑定、`file_key` 不匹配或身份无法确认时：**禁止调用 `figma_write`**，可按规则输出本地临时文字设计方案并明确标为「临时交付」，**不得伪造 Figma 文件/节点 ID，不得自动认定正式原型设计已完成**（工具映射参见 `adapters/codex/README.md` 与 `adapters/antigravity/README.md`）。如用户明确要求输出可交互 HTML 原型而非 Figma，且已通过需求门禁，可转用 `prototype-html` 技能并将文件输出至产品工作区。

**规则边界**：不得在原型中引入需求文档未确认的字段、状态或输入规则；发现缺口须先回到需求确认，不擅自脑补。

## 输出

按 `PM_WORKBENCH_ROOT/templates/artifacts/design/specification.md` 写 `design.md` 至用户指定的**产品工作区**任务目录（严禁写入公共仓库）：

- 任务编号、版本、负责人、上游文件与版本
- 关联 AC
- 参考原型与新稿（项目类型、历史页面、沿用部分、改动；新稿位置）
- 操作路径
- 权限、空态及失败反馈
- Figma 交付记录
- 门禁记录

公共仓库位置：`PM_WORKBENCH_ROOT/`

## 门禁

由设计负责人评审。通过后更新 status.md，调用 `pm-prd-prototype-review` 做一致性审查。

一致性审查通过后，原型才算定稿。审查规范见 `PM_WORKBENCH_ROOT/templates/artifacts/design/prd-prototype-review.md`。
