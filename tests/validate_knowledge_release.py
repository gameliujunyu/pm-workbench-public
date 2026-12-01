#!/usr/bin/env python3
"""V0.1.7 knowledge release contract and BUG-KB-001 regression checks."""

import json
import pathlib
import re
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
STANDARDS = [
    "knowledge-management-standard.md",
    "knowledge-metadata-contract.md",
    "knowledge-source-standard.md",
    "knowledge-reuse-standard.md",
    "knowledge-quality-security.md",
]
TEMPLATES = [
    "domain-knowledge.md",
    "model-knowledge.md",
    "design-knowledge.md",
    "management-knowledge.md",
    "ai-knowledge.md",
    "case-knowledge.md",
]
EXPECTED = {
    "knowledge-management-standard.md": "e803e89977dd0279a337bd1166756408cae418fe8a7f20426f9546419f03c33b",
    "knowledge-metadata-contract.md": "e134b8d6d7c8cd38daaef39101c91cffc4995db5ab277088be3a029d89696aef",
    "knowledge-source-standard.md": "e297627b16d29ac793c5e1b288c6def08963faed1582ae5cb6707179629d6c6e",
    "knowledge-reuse-standard.md": "2c53f6c6e0165363db945ac19ceb82f12b4fb30579ec269f21afc2b0b421c40b",
    "knowledge-quality-security.md": "c3d00c6603608fa09a87aed992eb51f082c76f689725dc6be90a74eb5b41329c",
    "domain-knowledge.md": "462caf4657b26f20f9f0315f84409e366176dc5edb7735e47f1f7a09a16787f1",
    "model-knowledge.md": "79b3917b481de36e88c503478bade77e3343d0b42d77dd3652f99dea1d734fdb",
    "design-knowledge.md": "d59d921d2a0b93940e3a95a9692f466fbbd5648445e1a9d2074d689d5ba37fc4",
    "management-knowledge.md": "4d1983e92776c7217ea1d3d7dad9570f7abdd862892b85cf43a31dd9c3300acb",
    "ai-knowledge.md": "dbb8f6e8abc2b3b8ddc0107058770e0487d89594eb426e48dedb22694cba2b81",
    "case-knowledge.md": "e279f4f51a411e9b849ce00939d1e0d8bc494fcc825aed6dae6c5b9afea1303c",
}


def digest(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parsed_related_is_valid(value, root):
    if not isinstance(value, str) or not value.startswith("[[") or not value.endswith("]]"):
        return False
    if '"' in value or "'" in value:
        return False
    target = (root / (value[2:-2] + ".md")).resolve()
    return target.is_relative_to(root.resolve()) and target.is_file()


def main():
    failed = 0
    print("=== V0.1.7 Knowledge Release Validation ===")
    for name in STANDARDS:
        path = REPO / "standards" / "knowledge" / name
        ok = path.is_file() and digest(path) == EXPECTED[name]
        print(f"[{'PASS' if ok else 'FAIL'}] standard {name}")
        failed += not ok
    for name in TEMPLATES:
        path = REPO / "templates" / "knowledge" / name
        ok = path.is_file() and digest(path) == EXPECTED[name]
        print(f"[{'PASS' if ok else 'FAIL'}] template {name}")
        failed += not ok
    contract = (REPO / "standards/knowledge/knowledge-metadata-contract.md").read_text()
    contract_ok = "带引号的[[Vault相对路径]]" in contract
    print(f"[{'PASS' if contract_ok else 'FAIL'}] contract declares Wikilink string list")
    failed += not contract_ok
    positive = "[[knowledge/K-2c7ab955-5689-4b4a-835b-79968732f93f]]"
    negative = '"[[knowledge/K-2c7ab955-5689-4b4a-835b-79968732f93f]]"'
    with tempfile.TemporaryDirectory(prefix="pm-workbench-knowledge-check-") as temp_root:
        root = pathlib.Path(temp_root)
        positive_target = root / "knowledge" / "K-2c7ab955-5689-4b4a-835b-79968732f93f.md"
        positive_target.parent.mkdir(parents=True, exist_ok=True)
        positive_target.write_text("", encoding="utf-8")
        pos_ok = parsed_related_is_valid(positive, root)
        neg_ok = not parsed_related_is_valid(negative, root)
    print(f"[{'PASS' if pos_ok else 'FAIL'}] BUG-KB-001 positive related value accepted")
    print(f"[{'PASS' if neg_ok else 'FAIL'}] BUG-KB-001 literal-quote negative rejected")
    failed += not pos_ok
    failed += not neg_ok
    config = json.loads((REPO / "config/knowledge-local.example.json").read_text())
    config_ok = config["sync"] is False and config["formal_vault"]["path"] == "" and config["template_folder"] == "99-知识库资源/模板"
    print(f"[{'PASS' if config_ok else 'FAIL'}] local knowledge config")
    failed += not config_ok
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
