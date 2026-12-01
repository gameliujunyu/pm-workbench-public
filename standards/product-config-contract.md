# 产品工作区配置契约（`product.yaml` v1.0）

本契约定义产品工作区根目录下的 `product.yaml` 配置结构，用于实现外部设计资产（当前仅限 Figma）的身份绑定与写入授权隔离。

## 1. 标准字段定义

| 字段路径 | 必填 | 允许值 / 格式 | 说明 |
| :--- | :--- | :--- | :--- |
| `schema_version` | 必填 | `"1.0"` | 配置结构版本 |
| `product_id` | 必填 | 小写英文/数字/连字符（如 `unified-portal`） | 产品唯一编号 |
| `product_name` | 必填 | 字符串 | 产品名称 |
| `environment` | 必填 | `test` \| `production` | 产品工作区环境 |
| `figma.enabled` | 必填 | `true` \| `false` | 是否允许该工作区使用 Figma 写入 |
| `figma.file_key` | 启用时建议必填 | Figma 稳定 File Key（如 `abc123XYZ`） | 优先用于精确身份核对 |
| `figma.file_url` | 可选 | `https://www.figma.com/...` | 用于人工核对或辅助提取 File Key |
| `figma.file_name` | 必填 | 字符串 | 仅作辅助展示与提示，**不得单独作为身份匹配依据** |
| `figma.write_policy` | 必填 | `bound_only` \| `confirm_each_write` \| `disabled` | 默认 `bound_only`（仅允许写入已绑定文件） |

## 2. 身份识别与授权规则
1. **连接不等于授权**：`figma_status` 连接成功、或当前仅连接唯一一个 Figma 文件，均不代表获得写入授权。
2. **稳定标识优先**：优先使用 `figma.file_key`（或等效稳定标识）与实际连接文件核对；**禁止仅因 `file_name` 相同就认定身份一致**。
3. **重命名兼容**：若 `file_key` 一致但 `file_name` 已在 Figma 中重命名，仍视为同一授权文件（可提示更新展示名称，不阻断）。
4. **环境隔离**：测试任务（`task_env=test` 或任务位于测试工作区）**禁止**写入 `environment: production` 的正式产品文件（除非另有显式授权策略且经用户确认）。
5. **禁止自动改绑**：当实际连接文件与 `product.yaml` 绑定不一致时，立即阻断并报告，**严禁**自动修改 `product.yaml` 绑定。
6. **MCP 能力限制处理**：若 `figma-ui-mcp` 未返回稳定 `fileKey`（例如仅返回 `fileName` 与 `sessionId`），校验器返回 `CONFIRM_REQUIRED`，必须明确报告“当前 MCP 无法提供稳定文件标识，未完成精确身份匹配”，并要求用户确认连接文件与写入范围。

## 3. 旧工作区兼容策略
- 若旧产品工作区缺少 `product.yaml`：
  - **不影响**普通问答、本地需求分析（`requirement.md`/`PRD.md`）及已有本地文档读取；
  - **不得**默认获得任何外部设计资产（Figma）写入授权，进入 Figma 写入前必须阻断或要求补充绑定并确认。
