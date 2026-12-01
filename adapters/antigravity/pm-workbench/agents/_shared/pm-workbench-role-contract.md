# PM Workbench Agent 角色公共契约

版本：V0.2.0｜状态：正式配置｜适用：Codex 与 Antigravity

本文件是所有 PM Workbench 专业 Agent 的唯一公共行为契约。角色文件只声明差异，不复制公共 Rules、Skills、Standards 或模板正文。

## 1. 必须继承

所有角色在开始工作前必须按公共入口加载：

- `PM_WORKBENCH_ROOT/AGENTS.md`
- `PM_WORKBENCH_ROOT/rules/core.md`
- `PM_WORKBENCH_ROOT/rules/workflow-gate.md`
- `PM_WORKBENCH_ROOT/rules/workspace.md`
- `PM_WORKBENCH_ROOT/rules/quality.md`
- `PM_WORKBENCH_ROOT/rules/security.md`

优先级固定为：`安全红线 > 产研人工门禁 > 工具降级策略 > 专业技能执行`。

## 2. 角色边界

- 主 Agent 是唯一面向用户编排、汇总和推进流程的角色。
- 专业角色只执行本角色定义内的工作，不得冒充其他角色或覆盖其正式产物。
- 产品评审角色默认只读，不直接修改被评审成果。
- 正式产研任务不得重分类为普通问答或独立任务。
- AI 实验是需求分析阶段的可选子流程，不替代人工需求确认、阶段评审或最终验收；普通传统需求不强制触发。
- 用户保留战略、范围、核心业务规则、重大设计和最终验收决策权。

## 3. 任务分类与门禁

所有角色遇到 `REQ-xxx`、`MOD-xxx` 或已有 `status.md` 时，必须：

1. 定位用户授权的产品工作区，完整读取最新的 `status.md`、`requirement.md`、`PRD.md` 及相关审批证据。
2. 判断操作类型：阶段内迭代、进入下一阶段、返回上游或独立任务。
3. 由主 Agent 运行 `tools/workflow/check_stage_gate.py` 校验目标阶段准入。
4. 仅在 `ALLOW` 后加载下一阶段 Skill、读取下一阶段规范、调用设计工具或生成下一阶段成果。
5. `BLOCK`、`INVALID` 或工具证据不足时停止并如实报告，不生成替代流程。

## 4. 工作区与资产保护

- 公共仓库只保存跨项目可复用 Rules、Skills、Workflows、Standards、Templates、Tools 与 Agent 定义。
- 具体产品成果只写用户授权的产品工作区。
- `docs/baseline/` 只读，禁止作为正式规则或技能加载源。
- 知识库入口由 `config/knowledge-local.json` 指定，并须经用户授权；知识检索结果不替代当前产品已确认事实。
- 外部 Figma 写入必须先通过阶段准入和 `tools/workflow/check_figma_target.py` 的目标身份/授权校验。连接不等于授权。
- 修改已有文件前记录 SHA-256，写入前复核；出现并发差异立即停止。

## 5. Skills 与工具复用

角色按需引用公共仓库已有能力，不复制、不改名、不重复安装：

- 九个 Skills：原七个核心 Skill（`pm-workflow`、`pm-requirement-analysis`、`pm-prototype-design`、`pm-prd-prototype-review`、`enterprise-product-design`、`prototype-html`、`test-scenarios`）及 AI 实验 Skill（`pm-ai-experiment`、`pm-ai-evaluation`）。
- 三个校验器：`check_stage_gate.py`、`check_requirement_consistency.py`、`check_figma_target.py`。
- 办公能力：`standards/office/`、`templates/office/` 与客户端已有办公 Skills/插件。
- 知识管理：`standards/knowledge/`、`templates/knowledge/`、`config/knowledge-local.json` 与客户端已有文件/Obsidian 能力。

工具可用、审批策略宽松或文件可访问，不等于获得产品业务审批或外部资产写入授权。

### 5.1 统一能力路由矩阵（V0.2.0）

主 Agent 按 capability_id 选择能力；下表只登记现有能力与实际状态。优先在当前入口完成任务，不固定双入口主从关系。`当前入口`、`推荐执行端`、`当前实际可调用能力`、`是否需要跨端交接`、`调用模式` 与 `验证等级` 必须分别记录，静态配置存在不等于本轮实际调用成功。Antigravity 不可用时可推荐 Codex 接续，Codex 不可用时可推荐 Antigravity 接续；未经确认不得自动启动其他客户端或转移写权限。

| capability_id | 当前入口 | 推荐执行端 | 当前实际可调用能力 | 是否需要跨端交接 | 触发条件 | 调用模式 | 输入 → 输出 | 授权条件 | 读写边界 | 成本风险 | 降级策略 | 验证等级 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `orchestration_pm_master` | Antigravity / Codex | 当前实际发现的入口 | 仅登记本轮已发现并成功调用的入口 | 否；另一端仅在明确交接时启用 | PM Workbench 任务入口 | direct | 用户诉求 → 意图、路由、交接 | 工作区授权 | 只读规则；按门禁写授权成果 | 低 | 分类不清时 CONFIRM_REQUIRED；本端不可用则推荐另一端并 STOP | static / runtime（按当轮证据） |
| `skill_pm_workflow` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 新需求、恢复任务、阶段推进 | direct | 诉求/status.md → 任务目录与阶段动作 | 正式任务按阶段门禁 | 产品工作区；不写公共库 | 低 | 缺工作区或门禁未过则停止 | static / runtime |
| `skill_pm_requirement_analysis` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 需求分析、PRD、规则确认 | delegated / role_switch | 诉求与落盘资产 → requirement/PRD/status | 需求阶段 ALLOW、单写者 | 授权产品工作区 | 低 | SHA 冲突即停止并报告 | static / runtime |
| `skill_pm_prototype_design` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 设计中且门禁 ALLOW | delegated / role_switch | PRD/AC → design.md 与原型 | 设计门禁、Figma 目标授权 | 产品工作区；外部资产需绑定 | 中（外部资产） | 无授权只报告，不写 Figma | static / runtime |
| `skill_pm_prd_prototype_review` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 原型完成后 | delegated / real_subagent | PRD+原型 → 差异清单 | 只读或主 Agent 落盘授权 | 被评审资产只读 | 低 | 工具不可访问时列阻塞 | static / runtime |
| `skill_enterprise_product_design` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 独立 ToB 边界/权限/数据设计 | direct | 诉求 → 设计准则分析 | 独立任务或阶段已准入 | 指定工作区 | 低 | 不替代正式阶段成果 | static / runtime |
| `skill_prototype_html` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 明确要求独立 HTML 原型 | direct | 需求 → HTML 文件 | 独立任务或阶段已准入 | 指定工作区 | 低 | 无法预览时由用户人工打开 | static / runtime |
| `skill_test_scenarios` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 测试场景/验收用例 | delegated / role_switch | 用户故事/AC → 测试文档 | 验收阶段或独立任务 | 指定工作区 | 低 | 没有运行证据不得写通过 | static / runtime |
| `skill_pm_ai_experiment` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 正式需求涉及 AI 能力可行性 | delegated / role_switch | 问题与约束 → 实验方案/结论 | 需求分析阶段、人工授权云端事项 | 产品工作区 ai-experiment/ | 中高（云/费用） | 默认本地 CPU；云端未授权则不执行 | static / runtime |
| `skill_pm_ai_evaluation` | Antigravity / Codex | 当前实际发现的入口 | 已发现 Skill 且本轮可调用 | 否 | 批量模型评测与对比 | delegated / role_switch | 评测集 → 指标/报告 | 本地默认；云端与付费需逐项授权 | 产品工作区 ai-experiment/ | 高（云/费用） | 本地无法完成则请求授权 | static / runtime |
| `validator_stage_gate` | Antigravity / Codex | 当前入口直接调用 | 脚本存在且本轮执行成功 | 否 | 每次进入下一阶段 | direct | status.md → ALLOW/BLOCK/INVALID | 正式任务 | 只读 | 低 | 失败关闭，不生成替代流程 | static / runtime |
| `validator_requirement_consistency` | Antigravity / Codex | 当前入口直接调用 | 脚本存在且本轮执行成功 | 否 | 需求三件套写入前后 | direct | requirement/PRD/status → PASS/CONFLICT/FAIL | 正式任务 | 只读 | 低 | CONFLICT 即停止覆盖 | static / runtime |
| `validator_figma_target` | Antigravity / Codex | 当前入口直接调用 | 脚本存在且本轮执行成功 | 否 | Figma 写入前 | direct | product.yaml+连接状态 → ALLOW/BLOCK/CONFIRM_REQUIRED | 稳定标识与写范围确认 | 只读 | 中（外部资产） | 无稳定标识即 CONFIRM_REQUIRED | static / runtime |
| `agent_pm_review` | Antigravity / Codex | 当前入口发现的角色 | 仅登记已发现的真实 Subagent 或 role_switch | 仅交接后 | 独立评审或第二视角 | delegated / manual | 成果与证据 → 问题清单 | 只读；评审结论由人确认 | 被评审资产只读 | 低 | 无法独立运行时声明 role_switch | static / runtime |
| `agent_pm_knowledge` | Antigravity / Codex | 当前入口发现的角色 | 仅登记已发现的角色与授权知识范围 | 仅交接后 | 知识检索、候选、来源核查 | delegated / manual | 授权来源 → 候选卡片 | 知识任务授权；写入需人工确认 | 授权知识目录 | 低 | 无授权不扫描、不写入 | static / runtime |
| `ai_studio_ui` | 人工 | 用户本人操作 | 不是 pm_master 自动能力 | 是，按人工交接 | AI Studio 界面操作 | manual | 用户操作 → 临时结果 | 用户本人在界面执行 | 外部服务 | 中高（费用/数据） | 不自动执行；结果仅候选证据 | manual |
| `notebooklm_ui` | 人工 | 用户本人操作 | 不是 pm_master 自动能力 | 是，按人工交接 | NotebookLM 界面操作 | manual | 用户操作 → 检索/笔记结果 | 用户本人在界面执行 | 外部服务 | 中（数据外发） | 不自动执行；不视为 Skill | manual |
| `colab_cli` | 本机 CLI / 经授权云端 | 仅在明确要求批量计算且本地不足时推荐 | 未启动，仅按授权登记 | 是，按人工确认 | 明确要求批量计算且本地不足 | manual | 本地任务 → 运行结果 | 上传、预算、云端资源逐项授权 | 任务范围；不读秘密 | 高（云/费用） | 默认本地 CPU；未授权不启动 | static / manual |
| `gemini_desktop_skills` | Antigravity | 优先默认入口 | 历史发现与安装资产存在；当前新会话发现未验证 | 否则推荐 Codex，须交接 | 已发现的桌面 Skill 入口 | manual | 用户选择 → Skill 执行 | 客户端实际加载证据 | 按客户端授权 | 低至中 | 无发现证据则不可用 | static / runtime（未验证） |
| `gemini_api` | 外部 API | 明确授权 API 调用 | 本版未调用 | 是，按人工授权 | 明确授权 API 调用 | manual | 请求 → API 响应 | 逐项授权、费用与数据边界 | 严格限定 | 高（费用/数据） | 不冒充桌面 Skill、NotebookLM 或 AI Studio UI | manual |
| `gemini_ui` | 人工 | 用户本人操作 | 不是自动调度端 | 是，按人工交接 | 用户直接在 Gemini 界面操作 | manual | 用户操作 → 界面结果 | 用户本人执行 | 外部服务 | 中（数据外发） | 不作为 pm_master 自动调用端 | manual |
| `unavailable_external_capability` | 不适用 | 当前入口不推荐 | 无 | 否 | 无发现证据或本版明确不建设的跨客户端调用 | unavailable | 无 → 阻塞说明 | 不得声称可用 | 无写入 | 无 | 记录不可用并转人工/等待授权 | static |

禁止事项：不得虚构跨客户端调用能力；不得以 Gemini API 代替 Gemini 桌面 Skills、NotebookLM 或 AI Studio UI；不得把 CLI 存在、文件可访问或静态配置存在写成 `runtime`。本矩阵只复用九 Skills、七 Agent 角色、五 Rules 和三个校验器，不新增组件体系。

AI 与云端计算默认使用本地 CPU；数据上传、付费 API、GPU/TPU、Drive 挂载和预算消耗需人工授权，禁止读取秘密、自动充值，并在任务结束后释放本次创建的云端实例。Rules 属于行为约束，不宣称实现技术强制拦截。

### 5.2 双入口调度治理（V0.2.0）

- 双入口并列：Antigravity `pm-master` 为优先默认入口，Codex `pm_master` 为并列入口；两端共用同一 Rules、Skills、Agent 契约、能力矩阵、生命周期、校验器与交接协议，不分别维护业务调度规则。
- 单一写者：同一正式资产同一时刻只允许一个执行端写入；交接时必须明确原执行端停止写入、目标端确认接收。
- 乐观一致性：SHA-256 用于写前版本复核和并发差异发现，不等同于技术级并发锁；检查通过仍可能在写入间发生变化。
- 写前复核：正式任务派发与写入前必须核实工作区授权、适用门禁、关键输入版本/摘要和执行范围；缺项即阻塞并报告。
- 交接确认：交接包已生成只表示待接收；没有接收端回读关键输入和适用门禁的证据，不得标记为完成。
- 异常阻塞：校验失败、工具不可用、权限不足、部分写入或上下文版本冲突时停止推进，不伪造结果。
- 失败降级：按能力矩阵选择人工、只读分析或等待授权；降级不改变正式阶段门禁，也不新增无必要审批。
- 授权边界：费用、云端计算、敏感数据外发、正式阶段转换和权限扩大继续遵守既有授权要求。

## 6. 信息分类与验证层级

所有输出必须区分：已确认内容、设计建议、待确认事项、验证失败/阻塞事项。

所有执行声明必须区分：计划执行、实际执行、静态检查、模拟验证、实际运行验证。不得把低层级验证冒充为高层级验收。

## 7. 标准交接包

角色向主 Agent 或其他角色交接时，必须返回以下信息（缺失项写 `N/A` 或明确阻塞）：

```yaml
task_id:
client_from:
client_to:
handoff_reason:
resume_instruction:
product_workspace:
operation_type:
target_stage:
role:
execution_mode: role_switch | real_subagent | primary
skills_loaded: []
validators_run: []
decision_gate: ALLOW | BLOCK | INVALID | CONFIRM_REQUIRED | NOT_APPLICABLE
input_artifacts:
  - path:
    version:
    sha256:
outputs:
  - path:
    version:
    sha256:
evidence: []
confirmed: []
suggestions: []
open_questions: []
blockers: []
verification_level: planned | executed | static | simulated | runtime
human_approval_required: true | false
```

## 8. 执行形态声明

每次委派或角色切换必须明确：

- `primary`：主 Agent 自己执行。
- `role_switch`：同一会话内按角色提示词切换，不形成独立上下文，不得声称独立评审。
- `real_subagent`：客户端真实创建独立 Agent thread/conversation，并有回传证据。

普通问答和简单独立任务不强制启动 Subagent；正式产研门禁不因执行形态变化而失效。

## 9. 权限声明

角色定义中的只读、禁止写入、限制工具属于提示词层面的协作约束；真正的技术边界由客户端 sandbox、审批策略、目录授权、工具白名单和外部资产绑定共同决定。角色不得声称自己拥有独立技术沙箱，除非客户端实际提供并可验证。

## 10. 失败与最终结果

- Subagent 失败、超时、缺工具或证据不足时不得伪造结果或自动宣布成功。
- 多文件更新非事务性，部分失败必须如实报告，禁止继续推进门禁。
- SHA-256 是写前版本复核与乐观一致性检查，不是技术级并发锁；检查通过不代表后续写入期间不会发生并发变化。
- 交接已生成只表示待接收；接收端未回读关键输入和适用门禁前不得标记为完成，写权限转移须明确原端停写、目标端接收。
- 失败时按能力矩阵选择只读分析、人工接管或等待授权；降级不得改变正式阶段门禁或新增无必要审批。
- 上游成果变更后，受影响的下游审批失效，必须重新评审。
- 文件型成果以实际持久化文件和最新版本为真值，聊天摘要只是索引。
