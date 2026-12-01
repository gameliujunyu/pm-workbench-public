---
name: pm-requirement-analysis
description: 产品需求分析。从原始诉求输出结构化 requirement.md 和正式 PRD.md，支持跨会话增量迭代与业务规则保护，通过人工门禁。触发词：需求分析、分析需求、写需求、写PRD、产品需求、补充需求、确认规则。
---

# PM · 需求分析（支持跨会话增量迭代）

VERSION=0.2.0

由 `pm-workflow` 在「需求分析中」阶段调用，或用户在已有需求上补充/确认业务规则时调用。

## 核心原则

- **本地最新产品资产是业务基线**，会话上下文仅作辅助信息，用户当前指令是本次变更输入；**严禁仅凭会话记忆覆盖已落盘的 `requirement.md`、`PRD.md` 或 `status.md`**。
- `requirement.md` 维护结构化业务规则清单（`BR-001` 起，见 `PM_WORKBENCH_ROOT/standards/business-rule-contract.md`）；`PRD.md` 依据已确认规则生成；`status.md` 仅记录阶段、待决数量与成果版本，不重复维护规则正文。

## 前置

1. 确认产品工作区与需求编号，确认 `status.md` 当前阶段为「需求分析中」（或已退回需求分析阶段）。
2. 用户提供原始诉求或本轮补充/确认指令；缺关键信息时列明待确认项，不编造，不无依据补写确认来源。
3. 大模块额外读取 `PM_WORKBENCH_ROOT/workflows/module-discovery.md`。

## 增量迭代 13 步执行顺序（严格遵守）

1. **识别工作区与编号**：定位用户指定的产品工作区与需求编号（如 `REQ-xxx`）。
2. **完整读取最新资产**：若任务目录下已存在 `requirement.md`、`PRD.md`、`status.md`，必须**完整读取**最新落盘文件（不跳过、不凭聊天记忆猜测）。
3. **识别当前基线**：提取现有成果版本号、全部 `已确认` 规则（`BR-xxx`）与 `待确认`/`待变更确认` 事项。
4. **记录修改前快照**：记录修改前各文件的 SHA-256 摘要（可通过 `check_requirement_consistency.py --snapshot` 获取）及已有 `BR-xxx` 规则基线。
5. **界定本次增量范围**：对照用户当前指令，明确本轮新增或修改的输入。
6. **分类规则变更**：将每项规则明确归类为「新增 / 修改 / 废弃 / 保持不变」：
   - 规则编号 `BR-xxx` 在同一需求内永久稳定，不得因排序或改版重编；
   - `已确认` 规则不得自动回退为 `待确认`，未经用户明确授权不得删除；
   - 用户明确修改 `已确认` 规则时，记录变更原因并置为 `待变更确认` 或更新版本后重新评审。
7. **冲突检查**：检查本次变更是否与已有 `已确认` 规则冲突；如有冲突，停止覆盖并列出冲突等待用户决策。
8. **精确局部增量编辑**：优先使用局部编辑工具（`edit_file`）更新变更条目，保留未变更规则与条款。
9. **写入前并发检查**：在写入/更新前核对目标文件摘要是否与第 4 步一致；若检测到已被其他会话修改，**立即停止覆盖并重新读取最新文件**。
10. **同步更新三份文件**：按序更新 `requirement.md`、`PRD.md`、`status.md`（待决数量与版本号须与规则清单一致）。多文件更新属非事务性操作，若中途部分失败，必须如实报告实际已改与未改状态，**禁止继续推进门禁**。
11. **回读落盘文件**：重新读取实际写入后的 `requirement.md`、`PRD.md`、`status.md`。
12. **执行一致性校验**：运行 `PM_WORKBENCH_ROOT/tools/workflow/check_requirement_consistency.py` 校验 `BR-xxx` 唯一性、状态合法性、已确认规则保留、待决数量、版本与 PRD/AC 引用一致性（注：脚本仅校验结构与引用，不替代人工语义评审）。
13. **提交或阻断**：校验通过后输出成果摘要；若校验失败或存在部分写入异常，立即停止并报告。

## 规范与模板（位于 `PM_WORKBENCH_ROOT/`）

- 填写规范：`templates/artifacts/requirement/specification.md`
- 业务规则契约：`standards/business-rule-contract.md`
- PRD 模板：`templates/artifacts/requirement/PRD-template.md`
- PRD 编写标准：`standards/prd-writing-standard.md`
- 状态契约：`standards/status-contract.md`
- 门禁：`templates/artifacts/requirement/gate.md`

## 输出（写入用户指定的产品工作区任务目录，严禁写入公共仓库）

- `requirement.md` — 含结构化 `BR-xxx` 业务规则清单、编号 AC、待决问题、门禁记录
- `PRD.md` — 仅保留面向协作方的正式产品规格（引用已确认 `BR-xxx`，不含 Agent 过程）
- `status.md` — 同步更新待决数量与当前 `PRD` 版本

## 门禁

**即使全部业务规则均已确认为「已确认」，仍必须单独执行人工需求评审门禁，不得自动跳过进入设计阶段。**

由产品负责人评审，逐项检查：
- `check_requirement_consistency.py` 校验通过，无未关闭 `待确认`/`待变更确认` 规则；
- `PRD.md` 范围、规则和 AC 与 `requirement.md` 已确认记录一致；
- 每条 AC 包含条件、操作和可观察结果。

通过后更新 `status.md` 人工审批记录与阶段为「设计中」，再经 `check_stage_gate.py` 校验 `ALLOW` 后方可调用 `pm-prototype-design`。退回则留在「需求分析中」记录缺口。
