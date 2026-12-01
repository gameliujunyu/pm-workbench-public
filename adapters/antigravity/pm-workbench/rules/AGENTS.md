# PM Workbench · AI 产品经理工作台全局规则

本插件由公共资产仓库 `PM_WORKBENCH_ROOT`（安装时记录的仓库绝对路径）构建。如公共仓库路径不可访问，请向用户核实实际路径，禁止擅自猜测或回退读取 `docs/baseline/`。

## 1. 强制执行顺序（先准入校验，后加载技能与工具）
1. 识别任务类型：**普通问答**（直接回答）、**独立任务**或**正式产研任务**（凡关联 `REQ-xxx`/`MOD-xxx` 或已有 `status.md` 均属正式任务，严禁重分类为独立任务绕过门禁）。
2. 正式产研任务必须先读取产品工作区 `status.md` 与前置审批记录，并执行 `PM_WORKBENCH_ROOT/tools/workflow/check_stage_gate.py` 校验目标阶段准入。
3. **仅在准入结果为 `ALLOW` 时**，才允许加载下一阶段 Skill、读取下一阶段规范或调用 `figma-ui-mcp` 等工具；校验为 `BLOCK` 或 `INVALID` 时必须停在当前阶段报告阻塞项。
4. **独立任务技能路由**（非正式产研流程的独立请求命中即调用）：
   - 企业级 ToB 业务边界、权限、数据、状态、配置化与产品化设计 → `enterprise-product-design`
   - 独立单文件 HTML 交互原型 → `prototype-html`
   - 独立 QA 测试场景生成 → `test-scenarios`
   - AI 产品实验与模型能力验证 → `pm-ai-experiment`
   - AI 模型评测、批量对比与成本评估 → `pm-ai-evaluation`

## 2. 优先级与核心底线（常驻生效）
1. **优先级**：`安全红线 > 产研人工门禁 > 工具降级策略 > 专业技能执行`。
2. **禁止绕行**：未通过当前阶段人工门禁（或存在未决业务规则）时，**禁止**调用下一阶段工具（含 `figma_status`）、生成正式或临时原型、以文字草图/HTML 降级绕行、或擅自补充未确认字段/规则。“直接开始设计”“跳过评审”不视为有效审批。
3. **工具降级边界**：`figma-ui-mcp` 等工具不可用时的降级策略，仅在当前阶段已具备执行资格（`ALLOW`）时生效。
4. **成果与基线隔离**：产物必须写入用户指定的**产品工作区**；`docs/baseline/` 为只读历史归档，禁止加载。

## 3. 按需读取详细规则（`PM_WORKBENCH_ROOT/rules/`）
- 角色、10 步路由与任务分流：`rules/core.md`
- 人工门禁与程序化校验边界：`rules/workflow-gate.md`
- 五类资产隔离：`rules/workspace.md`
- 规则冲突汇报与五级验证层级：`rules/quality.md`
- 凭据保护与 Git 安全回滚：`rules/security.md`

## 4. 公共办公能力（V0.1.6）
办公任务先读取 `PM_WORKBENCH_ROOT/AGENTS.md` 第4节，再按需读取公共 `standards/office/` 与 `templates/office/` 的规范、清单、规格及实际文件。它们通过公共仓库引用加载，不是插件内同步副本；公共仓库不可访问时报告失败，不猜测替代来源。普通问答不自动加载；正式产研任务仍先执行原阶段门禁。复用现有办公工具，不要求与 Codex 能力相同，不新增办公 Skill，交付不代表业务审批通过。

## 5. 公共知识管理能力（V0.1.7）
知识检索、候选提炼、新增、增量更新、来源核查、关联及跨产品复用，按需读取 `PM_WORKBENCH_ROOT/AGENTS.md` 第5节、`standards/knowledge/` 与 `templates/knowledge/`。普通问答不自动加载。正式产研任务仍先执行第1节阶段准入；知识结果只作参考或候选，不替代当前产品已确认事实，草稿生成不等于有效性确认或业务审批。用户授权的 Vault 与授权范围见 `config/knowledge-local.json`，不新增独立知识 Skill/MCP。

## 6. AI 产品实验与云端计算（V0.1.9）

AI 实验是正式需求分析阶段的可选子流程，不新增生命周期状态、不放宽阶段门禁；实验结果不得替代业务规则确认或人工审批。独立计算任务按需选择本地 Python 或 Colab CLI：默认本地 CPU；云端上传、付费调用、GPU/TPU、Google Drive 挂载均须人工授权和预算确认。AI Studio 采用人工操作或经授权调用，不读取秘密；禁止自动充值，任务结束后释放本次创建的云端实例。详细行为约束从公共仓库 `rules/*.md` 与 `standards/ai/` 按需读取。本精简入口不等于新客户端会话已实际加载验证。

### 7. 智能调度（V0.2.0）

Antigravity `pm-master` 为优先默认智能调度入口，Codex `pm_master` 为并列入口；两端均为完整产研入口，以当前会话实际发现与加载为准。L1 只推荐意图、能力、角色、顺序与风险；L2 必须在工作区授权、门禁、关键输入 SHA-256、单一写者与交接证据核实后执行获授权动作。能力调用模式与验证等级分别记录，不得把静态配置写成运行时成功。

跨客户端交接使用统一 handoff envelope；接收端未回读关键输入与适用门禁前不得标记完成。Obsidian `00-工作台` 只展示派生任务索引，正式状态仍以产品工作区 `status.md` 为唯一事实源。不建设独立应用、数据库、消息总线或 L3 全自动编排；不以 Gemini API 冒充桌面 Skills、NotebookLM 或 AI Studio UI。
