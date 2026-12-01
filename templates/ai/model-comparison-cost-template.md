# 模型对比及成本评估模板

> 使用说明：复制本模板到授权产品工作区的 AI 实验目录。实测与估算分开填写；未运行项写“未实测”。

## 1. 对比范围

| 项目 | 内容 |
| :--- | :--- |
| 产品/需求编号 | `{{REQUIRED}}` |
| 关联实验/评测 | `{{REQUIRED}}` |
| 数据集版本 | `{{REQUIRED}}` |
| 候选方案 | `{{REQUIRED:模型/Prompt/参数版本}}` |
| 对比口径 | `{{REQUIRED}}` |
| 预算上限与授权 | `{{REQUIRED}}` |

## 2. 指标对比

| 方案 | 准确率 | 稳定性 | 延迟 | 异常率 | 成本 | 验证层级 | 证据路径 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 方案 A | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| 方案 B | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED}}` | `{{REQUIRED}}` |

## 3. 成本口径

| 项目 | 方案 A | 方案 B | 口径说明 |
| :--- | :--- | :--- | :--- |
| 输入 Token | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED}}` |
| 输出 Token | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED}}` |
| 调用次数 | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | `{{REQUIRED}}` |
| 计算资源 | `{{REQUIRED/未实测}}` | `{{REQUIRED/未实测}}` | CPU/GPU/TPU 及授权状态 |
| 单价来源 | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| 币种与税费 | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` |

## 4. 结论与限制

- 推荐方案：`{{REQUIRED:待人工确认}}`
- 适用条件：`{{REQUIRED}}`
- 不适用条件：`{{REQUIRED}}`
- 主要风险：`{{REQUIRED}}`
- 成本估算假设：`{{REQUIRED}}`
- 待确认事项：`{{REQUIRED}}`
- 是否需补充实验：`{{REQUIRED}}`
