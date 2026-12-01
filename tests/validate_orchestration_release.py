#!/usr/bin/env python3
"""Static validation for PM Workbench V0.2.0 intelligent orchestration contract."""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CONTRACT = REPO / "agents/_shared/pm-workbench-role-contract.md"
HANDOFF = REPO / "agents/_shared/handoff-envelope.md"
MASTER = REPO / "agents/pm-master.md"
PLUGIN_MASTER = REPO / "adapters/antigravity/pm-workbench/agents/pm-master.md"


def main():
    errors = []
    contract = CONTRACT.read_text(encoding="utf-8")
    handoff = HANDOFF.read_text(encoding="utf-8")
    master = MASTER.read_text(encoding="utf-8")
    plugin_master = PLUGIN_MASTER.read_text(encoding="utf-8")

    orchestration_markers = [
        "task_class", "signals", "workspace", "requirement_ref", "route_to",
        "needs_human_confirm", "统一能力路由矩阵", "direct", "delegated",
        "manual", "unavailable", "当前入口", "推荐执行端", "当前实际可调用能力",
        "是否需要跨端交接", "调用模式", "降级策略", "验证等级", "Gemini API",
        "NotebookLM", "AI Studio UI", "单一写者", "乐观一致性", "技术级并发锁",
        "优先默认入口", "并列入口", "不分别维护业务调度规则",
    ]
    for needle in orchestration_markers:
        if needle not in master and needle not in contract:
            errors.append(f"orchestration marker missing: {needle}")

    for field in ["client_from", "client_to", "handoff_reason", "resume_instruction"]:
        if field not in handoff or field not in contract:
            errors.append(f"handoff field missing: {field}")

    for field in ["task_id", "product_workspace", "operation_type", "target_stage"]:
        if field not in handoff or field not in contract:
            errors.append(f"legacy handoff field missing: {field}")

    if master.split("---\n", 2)[-1].strip() != plugin_master.split("---\n", 2)[-1].strip():
        errors.append("pm-master body differs from Antigravity plugin source")

    if errors:
        print("FAIL: orchestration validation failed")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS: V0.2.0 orchestration contract validation")
    print("  intent fields: 6")
    print("  handoff fields: 4")
    return 0


if __name__ == "__main__":
    sys.exit(main())
