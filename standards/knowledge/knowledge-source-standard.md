# 知识来源规范
版本：草案0.1｜未发布。

Frontmatter sources仅列S01等来源键；正文“来源记录”是唯一来源细节表，一键一行，ID不得重用覆盖历史依据。
列：source_id、source_kind、workspace_id、product_id、task_id、relative_path、locator、source_version、source_sha256、checked_at、relation、availability。
source_kind取product_artifact/public_asset/external_reference/personal_experience。产品成果必填工作区与产品标识，关联任务时填真实任务标识；未关联则空，不编造REQ。relative_path相对已授权根，locator指章节/对象；外部资料保留原引用但不自动联网。来源版本无标记写“未标版本”；本地可读来源记录原始字节SHA-256，缺失摘要注明原因。checked_at仅实际核对后填写；relation取依据/案例/反例/补充/替代依据；availability取已核对/未核对/已变更/不可访问。

根映射由用户授权：workspace_id→根路径、可读/可写范围；不是凭据文件。路径resolve后不得逃逸授权根，符号链接越界拒绝。无权限与无文件分开报告，不扩大扫描。真实产品工作区不放入本测试包；测试的SIM-WORKSPACE只映射sample-vault/sources，源文件均为虚构产品“企业内部会议室预约平台”。

引用、编辑或发起检查时比较来源版本与SHA-256：变动仅说明需复核，不自动判断哪条业务规则变化；实际发现后列待更新建议，按维护授权写入状态。不可访问记录不可访问，不伪称已变更。未部署监控，不保证自动捕获变化；检索时披露检查时间。
追加替代来源时保留旧source_id/旧版本及变更原因；修订记录可记旧摘要。知识间关联指针不等于来源依据；正式审批仍在原工作区，不能用知识状态替代。详见[复用规范](knowledge-reuse-standard.md)。
