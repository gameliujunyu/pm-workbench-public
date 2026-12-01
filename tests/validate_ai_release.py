#!/usr/bin/env python3
"""Static release validation for PM Workbench V0.2.0 intelligent orchestration release."""

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

SKILLS = [
    "skills/pm-ai-experiment/SKILL.md",
    "skills/pm-ai-experiment/VERSION",
    "skills/pm-ai-evaluation/SKILL.md",
    "skills/pm-ai-evaluation/VERSION",
]
STANDARDS = [
    "standards/ai/ai-product-experiment-standard.md",
    "standards/ai/ai-model-evaluation-standard.md",
    "standards/ai/cloud-computing-usage-standard.md",
]
TEMPLATES = [
    "templates/ai/ai-experiment-plan-template.md",
    "templates/ai/model-evaluation-dataset-template.md",
    "templates/ai/ai-experiment-report-template.md",
    "templates/ai/model-comparison-cost-template.md",
]
VALIDATORS = [
    "tools/workflow/check_stage_gate.py",
    "tools/workflow/check_requirement_consistency.py",
    "tools/workflow/check_figma_target.py",
]
ENTRY_TEXTS = [
    "AGENTS.md",
    "rules/core.md",
    "rules/workflow-gate.md",
    "rules/workspace.md",
    "rules/quality.md",
    "rules/security.md",
    "adapters/antigravity/pm-workbench/rules/AGENTS.md",
]
SAFETY_MARKERS = ["本地 CPU", "人工授权", "不读取秘密", "释放", "AI 实验"]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def main():
    errors = []
    print("=== V0.2.0 Intelligent Orchestration Release Validation ===")

    for rel in SKILLS + STANDARDS + TEMPLATES + VALIDATORS:
        ok = (REPO / rel).is_file()
        print(f"[{'PASS' if ok else 'FAIL'}] asset {rel}")
        if not ok:
            errors.append(f"missing asset: {rel}")

    skill_dirs = sorted(p.name for p in (REPO / "skills").iterdir() if p.is_dir())
    if len(skill_dirs) != 9:
        errors.append(f"skill count {len(skill_dirs)} != 9")
    print(f"[{'PASS' if len(skill_dirs) == 9 else 'FAIL'}] skill count = {len(skill_dirs)}")

    agent_files = sorted(p.stem for p in (REPO / "agents").glob("*.md"))
    if len(agent_files) != 7:
        errors.append(f"agent role count {len(agent_files)} != 7")
    print(f"[{'PASS' if len(agent_files) == 7 else 'FAIL'}] agent role count = {len(agent_files)}")

    plugin = json.loads(read("adapters/antigravity/pm-workbench/plugin.json"))
    version_ok = plugin.get("version") == "0.2.0"
    print(f"[{'PASS' if version_ok else 'FAIL'}] plugin version = {plugin.get('version')}")
    if not version_ok:
        errors.append("plugin version != 0.2.0")

    sync_text = read("adapters/antigravity/sync_plugin.py")
    match = re.search(r"CORE_SKILLS = \[(.*?)\]", sync_text, re.S)
    bundled = re.findall(r'"([^"]+)"', match.group(1)) if match else []
    if len(bundled) != 9 or "pm-ai-experiment" not in bundled or "pm-ai-evaluation" not in bundled:
        errors.append(f"sync CORE_SKILLS unexpected: {bundled}")
    print(f"[{'PASS' if len(bundled) == 9 else 'FAIL'}] sync CORE_SKILLS = {len(bundled)}")

    for rel in ["README.md", "CHANGELOG.md"]:
        ok = "0.2.0" in read(rel)
        print(f"[{'PASS' if ok else 'FAIL'}] {rel} declares 0.2.0")
        if not ok:
            errors.append(f"{rel} missing 0.2.0")

    combined = "\n".join(read(rel) for rel in ENTRY_TEXTS)
    for marker in SAFETY_MARKERS:
        ok = marker in combined
        print(f"[{'PASS' if ok else 'FAIL'}] entry safety marker: {marker}")
        if not ok:
            errors.append(f"missing entry safety marker: {marker}")

    if errors:
        print(f"FAIL: {len(errors)} issue(s)")
        for error in errors:
            print(f"- {error}")
        sys.exit(1)

    print("PASS: V0.2.0 static release assets validated")


if __name__ == "__main__":
    main()
