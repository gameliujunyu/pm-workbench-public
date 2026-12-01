# PM Workbench · 仓库级 Agent 入口规范

本仓库为 Codex 与 Antigravity 共用的 AI 产品经理工具包。`PM_WORKBENCH_ROOT` 指本文件所在仓库的绝对路径。文档中的 `PM_WORKBENCH_ROOT/…` 均相对此根目录解析。

## 1. 强制执行顺序（先校验，后加载技能/工具）
1. 识别**普通问答**（直接回答）、**独立任务**（按下方路由表）或**正式产研任务**（关联需求/已有 `status.md`，严禁重分类为独立任务绕过门禁）。
2. 正式产研任务必须先读取工作区 `status.md` 与审批记录，并运行 `PM_WORKBENCH_ROOT/tools/workflow/check_stage_gate.py` 校验目标阶段准入。
3. **仅在准入结果为 `ALLOW` 时**，才允许加载下一阶段专业 Skill、读取设计规范或调用 `figma-ui-mcp` 等工具；`BLOCK`/`INVALID` 一律停在当前阶段。
4. 独立任务路由：ToB 企业软件设计 → `enterprise-product-design`；HTML 交互原型 → `prototype-html`；测试场景 → `test-scenarios`。
5. AI 实验任务路由：正式需求涉及模型能力、Prompt、结构化输出、Function Calling、RAG、Agent 能力或 AI MVP 可行性时，在需求分析阶段按需加载 `pm-ai-experiment` 与 `pm-ai-evaluation`；普通传统需求不触发。独立计算任务按本地 Python / Colab CLI 规范选择，AI 实验不新增生命周期状态、不改变三个校验器与人工审批。

## 2. 优先级与核心底线
- **优先级**：`安全红线 > 产研人工门禁 > 工具降级策略 > 专业技能执行`。工具降级仅在阶段已获 `ALLOW` 时生效，严禁用文字草图/HTML 绕过门禁。
- **禁止行为**：未获门禁通过时，禁止调用下一阶段工具、生成正式/临时成果或擅自编造待确认业务规则；“直接开始设计/跳过评审”不构成有效审批。
- **基线与成果隔离**：`docs/baseline/` 禁止作为正式技能/规则加载；产物必须写入用户产品工作区。

## 3. 详细规则按需读取（`rules/`）
- [rules/core.md](rules/core.md) · [rules/workflow-gate.md](rules/workflow-gate.md) · [rules/workspace.md](rules/workspace.md) · [rules/quality.md](rules/quality.md) · [rules/security.md](rules/security.md)

## 4. 公共办公任务（V0.1.6）
普通问答不自动加载办公规范。独立办公任务可直接使用用户授权的 Office 源文件；关联正式产研任务时，先遵循原有阶段准入、业务规则保护、增量一致性与工作区隔离规则。

办公任务按需读取 [公共交付规范](standards/office/office-delivery-standard.md)、对应格式规范（[Word](standards/office/word-standard.md)、[Excel](standards/office/excel-standard.md)、[PowerPoint](standards/office/powerpoint-standard.md)、[PDF](standards/office/pdf-standard.md)）及 [质量审查规范](standards/office/office-quality-review.md)。使用模板时，先读取 [模板入口](templates/office/README.md)、清单、对应模板规格及实际模板文件，复制后写入授权输出位置，保护源文件。

优先复用现有客户端工具及办公 Skills，不新增独立 pm-office Skill，不要求双端底层能力相同。能力受限时明确说明，可建议切换至已验证可用的客户端；文件生成与交付不代表任何业务审批通过。外部资产保护规则继续生效。

## 5. 知识管理任务（V0.1.7）

知识检索、候选提炼、新增、增量更新、来源核查、知识关联和跨产品复用，按需读取 [知识管理入口](standards/knowledge/README.md)；普通问答不自动加载知识规范。正式产研任务仍先执行第 1–3 节阶段准入，知识检索结果只作参考或候选，不替代当前产品已确认的业务事实或审批。草稿生成不代表知识有效确认。
