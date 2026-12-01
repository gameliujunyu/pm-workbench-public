---
knowledge_id: '{{AUTO:knowledge_id}}'
title: '{{REQUIRED:title}}'
knowledge_type: 通用业务模型
domain: []
tags: []
status: 草稿
version: '0.1'
sources: []
related: []
sensitivity: 待确认
created_at: '{{AUTO:created_at}}'
updated_at: '{{AUTO:updated_at}}'
product_scope: []
---

# {{REQUIRED:title}}

## 适用范围
{{REQUIRED:说明适用对象与产品边界}}

## 对象与关系
{{REQUIRED:按来源填写，不编造业务事实}}

## 状态与流程
{{REQUIRED:按来源填写，不编造业务事实}}

## 输入输出和变体
{{REQUIRED:按来源填写，不编造业务事实}}

## 来源记录
| source_id | source_kind | workspace_id | product_id | task_id | relative_path | locator | source_version | source_sha256 | checked_at | relation | availability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

无来源时保持空表，sources=[]；事实依据缺失不得确认有效。

## 关联知识
{{OPTIONAL:补充、对比、依赖等关系；无则写无}}

## 适用条件和限制
{{REQUIRED:列出不可套用的情况}}

## 维护说明
生成后保持草稿；引用时显式复核来源。具体修改需授权，读写前摘要/备份/回读，不是强制锁。

## 变更记录
仅在实际修改后记录操作者、时间、版本与范围；不得预填有效性确认。
