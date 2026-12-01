# 模型评测数据集模板

> 使用说明：复制本模板到授权产品工作区的 AI 实验目录。只记录公开或脱敏样例；未知项写待确认。

## 1. 数据集信息

| 项目 | 内容 |
| :--- | :--- |
| 产品/需求编号 | `{{REQUIRED}}` |
| 关联实验 | `{{REQUIRED:EXP-XXX}}` |
| 数据集版本 | `{{REQUIRED:v0.1}}` |
| 来源与授权 | `{{REQUIRED}}` |
| 敏感等级 | `{{REQUIRED}}` |
| 覆盖场景 | `{{REQUIRED:正常/边界/异常}}` |

## 2. 评分口径

- 准确率定义：`{{REQUIRED:分母、命中规则、人工复核方式}}`
- 稳定性定义：`{{REQUIRED:重复次数、一致率口径}}`
- 延迟口径：`{{REQUIRED:端到端/模型调用、样本量、统计方式}}`
- 错误分类：`{{REQUIRED:幻觉/格式错/拒答/工具失败/超时/权限不足/其他}}`

## 3. 评测样例

| 样例 ID | 场景类型 | 输入（脱敏） | 期望输出 | 评分规则 | 来源 | 敏感等级 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| EVAL-001 | 正常 | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{OPTIONAL}}` |
| EVAL-002 | 边界 | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{OPTIONAL}}` |
| EVAL-003 | 异常 | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{OPTIONAL}}` |

## 4. 使用记录

| 执行端 | 模型/Prompt 版本 | 执行时间 | 结果路径 | 验证层级 | 授权状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `{{REQUIRED:本地/Colab}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` |
