#!/usr/bin/env python3
"""Static validation for PM Workbench global rules (AG-05.4)."""

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED_RULES = [
    "rules/README.md",
    "rules/core.md",
    "rules/workflow-gate.md",
    "rules/workspace.md",
    "rules/quality.md",
    "rules/security.md",
]

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+\.md)\)")


def main():
    failed = 0
    print("=== AG-05.4 Global Rules Static Validation ===")

    agents_path = os.path.join(REPO, "AGENTS.md")
    agents_size = os.path.getsize(agents_path)
    print(f"[{'PASS' if agents_size <= 4096 else 'FAIL'}] Root AGENTS.md size = {agents_size} bytes (limit <= 4096)")
    if agents_size > 4096:
        failed += 1

    total_rules_size = 0
    for rel in REQUIRED_RULES:
        p = os.path.join(REPO, rel)
        if not os.path.isfile(p):
            print(f"[FAIL] Missing {rel}")
            failed += 1
            continue
        sz = os.path.getsize(p)
        total_rules_size += sz
        with open(p, "r", encoding="utf-8") as f:
            text = f.read()
        # Check relative markdown links inside rules/
        base_dir = os.path.dirname(p)
        broken = []
        for link in LINK_RE.findall(text):
            if link.startswith("http"):
                continue
            target = os.path.normpath(os.path.join(base_dir, link))
            if not os.path.exists(target):
                broken.append(link)
        ok = (sz <= 24000) and (not broken)
        if not ok:
            failed += 1
        print(f"[{'PASS' if ok else 'FAIL'}] {rel}: size={sz} bytes, broken_links={broken}")

    print(
        f"[{'PASS' if total_rules_size <= 24000 else 'FAIL'}] "
        f"Total rules/*.md size = {total_rules_size} bytes (single-file cap 24000)"
    )
    if total_rules_size > 24000:
        failed += 1

    # Check adapters mention rule loading
    for adapter in ["adapters/codex/README.md", "adapters/antigravity/README.md"]:
        p = os.path.join(REPO, adapter)
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read()
        has_rules_sec = "规则加载适配" in txt
        if not has_rules_sec:
            failed += 1
        print(f"[{'PASS' if has_rules_sec else 'FAIL'}] {adapter}: has_rules_section={has_rules_sec}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
