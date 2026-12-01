#!/usr/bin/env python3
"""Static and simulated I/O validation for PM Workbench core skills (AG-05.3)."""

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = [
    "pm-workflow",
    "pm-requirement-analysis",
    "pm-prototype-design",
    "pm-prd-prototype-review",
    "enterprise-product-design",
    "prototype-html",
    "test-scenarios",
    "pm-ai-experiment",
    "pm-ai-evaluation",
]

REF_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_/-])((?:workflows|standards|templates|skills|adapters|docs)/[A-Za-z0-9_./-]+\.(?:md|html))"
)

GATE_MARKERS = {
    "pm-workflow": ["产品验收", "手动评审", "status.md"],
    "pm-requirement-analysis": ["## 门禁", "由产品负责人评审", "status.md"],
    "pm-prototype-design": ["## 门禁", "由设计负责人评审", "figma_status"],
    "pm-prd-prototype-review": ["## 双向审查", "## 关闭条件", "待核实"],
    "enterprise-product-design": ["## 一、总体设计原则", "## 三、权限设计原则"],
    "prototype-html": ["左右分栏布局", "pointer-events-none", "DOMContentLoaded"],
    "test-scenarios": ["## Step-by-Step Process", "## Scenario Template"],
    "pm-ai-experiment": ["人工授权", "可选子流程", "产品工作区"],
    "pm-ai-evaluation": ["本地 CPU", "人工授权", "产品工作区"],
}


def check_frontmatter(skill_dir, text):
    if not text.startswith("---"):
        return False, "Missing YAML frontmatter"
    parts = text.split("---", 2)
    if len(parts) < 3:
        return False, "Malformed YAML frontmatter"
    fm = parts[1]
    name = None
    desc = False
    for line in fm.splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip("\"'")
        if line.startswith("description:"):
            desc = len(line.split(":", 1)[1].strip()) > 0 or ">" in line or "|" in line
    if name != skill_dir:
        return False, f"name '{name}' != dir '{skill_dir}'"
    if not desc:
        return False, "Missing or empty description"
    return True, "OK"


def main():
    failed = 0
    print("=== AG-05.3 Skill Static & Simulated Validation ===")
    for s in SKILLS:
        p = os.path.join(REPO, "skills", s, "SKILL.md")
        if not os.path.isfile(p):
            print(f"[FAIL] {s}: SKILL.md missing")
            failed += 1
            continue
        with open(p, "r", encoding="utf-8") as f:
            text = f.read()

        # 1. Frontmatter
        ok_fm, msg_fm = check_frontmatter(s, text)
        # 2. Hardcoded Codex private path
        has_codex_priv = "/.codex/.chatgpt-projects/" in text
        # 3. References integrity
        refs = sorted(set(REF_PATTERN.findall(text)))
        missing_refs = [r for r in refs if not os.path.exists(os.path.join(REPO, r))]
        # 4. Gate / rule markers
        missing_markers = [m for m in GATE_MARKERS[s] if m not in text]
        # 5. Output isolation check
        has_output_guard = ("产品工作区" in text) or ("product workspace" in text)

        ok = ok_fm and not has_codex_priv and not missing_refs and not missing_markers and has_output_guard
        status = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print(
            f"[{status}] {s}: fm={msg_fm}, codex_priv={has_codex_priv}, "
            f"refs={len(refs)} (missing={missing_refs}), "
            f"missing_markers={missing_markers}, output_guard={has_output_guard}"
        )

    # Simulated workflow chain check
    chain_files = [
        "workflows/lifecycle.md",
        "workflows/states.md",
        "workflows/module-discovery.md",
        "standards/terminology.md",
        "standards/prd-writing-standard.md",
        "standards/new-project-design-style.md",
        "templates/artifacts/requirement/specification.md",
        "templates/artifacts/requirement/PRD-template.md",
        "templates/artifacts/requirement/gate.md",
        "templates/artifacts/design/specification.md",
        "templates/artifacts/design/prd-prototype-review.md",
        "templates/artifacts/test/specification.md",
        "templates/artifacts/test/gate.md",
        "skills/prototype-html/assets/example.html",
        "standards/ai/ai-product-experiment-standard.md",
        "standards/ai/ai-model-evaluation-standard.md",
        "standards/ai/cloud-computing-usage-standard.md",
        "templates/ai/ai-experiment-plan-template.md",
        "templates/ai/model-evaluation-dataset-template.md",
        "templates/ai/ai-experiment-report-template.md",
        "templates/ai/model-comparison-cost-template.md",
        "adapters/codex/README.md",
        "adapters/antigravity/README.md",
        "agents/_shared/pm-workbench-role-contract.md",
        "agents/_shared/handoff-envelope.md",
        "agents/pm-master.md",
    ]
    missing_chain = [c for c in chain_files if not os.path.exists(os.path.join(REPO, c))]
    print(f"[{'PASS' if not missing_chain else 'FAIL'}] Simulated chain dependencies: missing={missing_chain}")
    if missing_chain:
        failed += 1

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
