# 从诉求到验收

先判断工作范围：项目初期或新增完整模块走[模块级流程](module-discovery.md)；边界清楚的单点迭代直接走下表。

阶段 | 输入 | 输出 | 组织评审
---|---|---|---
需求分析中 | 原始诉求、历史需求与业务规则 | [需求记录与正式 PRD](../templates/artifacts/requirement/specification.md) | 产品负责人
设计中 | 已通过的需求说明 | [设计说明](../templates/artifacts/design/specification.md) | 设计负责人
开发交接中 | 已通过的需求与设计说明 | [开发交接](../templates/artifacts/development-handoff/specification.md) | 开发负责人
实现中 | 已通过的开发交接及实际修改 | [代码变更记录](../templates/artifacts/code-change/specification.md) | 开发负责人
验证中 | 已通过的代码变更记录与对应环境 | [测试报告](../templates/artifacts/test/specification.md) | 测试负责人

产物写入任务目录，按对应 gate.md 评审。交接时提供任务编号、上游版本、产物位置和待处理事项。验收后把确认的长期规则、页面索引或重复缺陷模式提炼到项目知识目录，注明来源任务和确认日期。

原型完成后、设计定稿前，执行[PRD 与原型一致性审查](../templates/artifacts/design/prd-prototype-review.md)；未关闭的界面缺失或冲突退回修订。

## AI 实验可选子流程（V0.1.9）

需求分析阶段可针对 AI 产品能力增加轻量实验：确认业务必要性 → 设计最小实验 → 本地优先执行 → 记录准确率、稳定性、延迟、成本与异常 → 将结论作为需求评审候选证据。它不新增生命周期状态，不替代人工需求确认或阶段审批；传统企业软件需求沿用上表流程。独立计算任务按 `rules/security.md` 与 AI 云端计算规范执行，不生成本流程的正式成果。
