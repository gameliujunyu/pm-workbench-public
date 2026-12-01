# 公共知识管理规范入口

版本：V0.1.7｜来源：AG-05.8.3 草案 0.1，经 AG-05.8.4/05 验证后正式接入。

按需读取以下规范：

- [知识管理规范](knowledge-management-standard.md)
- [知识元数据契约](knowledge-metadata-contract.md)
- [知识来源规范](knowledge-source-standard.md)
- [知识复用规范](knowledge-reuse-standard.md)
- [知识质量与安全规范](knowledge-quality-security.md)

模板入口见 `templates/knowledge/README.md`。本地正式 Vault 路径、授权范围及模板位置见相对路径配置 `config/knowledge-local.json`；从 `config/knowledge-local.example.json` 复制建立本地配置并填写自己的绝对路径。配置缺失、路径留空或未经授权时，询问用户并暂停 Vault 读写。知识检索结果只能作为参考或候选，不替代当前产品工作区中的已确认业务事实。
