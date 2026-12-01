#!/usr/bin/env python3
"""Static validation for PM Workbench V0.2.0 Agent configuration."""

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = REPO_ROOT / "agents"
SHARED_DIR = AGENTS_DIR / "_shared"
AGENT_NAMES = [
    "pm-master",
    "pm-planning",
    "pm-requirement",
    "pm-design",
    "pm-review",
    "pm-acceptance",
    "pm-knowledge",
]
SHARED_FILES = [
    "pm-workbench-role-contract.md",
    "handoff-envelope.md",
    "codex-agent-generation.md",
]
REQUIRED_SECTIONS = [
    "## 职责",
    "## 输入",
    "## 输出",
    "## 适用场景",
    "## Skills 映射",
    "## 权限与禁止事项",
    "## 人工决策边界",
    "## 成果交接",
]
CODEX_AGENTS = REPO_ROOT / "adapters/codex/agents"
AG_PLUGIN = REPO_ROOT / "adapters" / "antigravity" / "pm-workbench"
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)


def frontmatter(text: str) -> dict:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    result = {}
    list_key = None
    for line in match.group(1).splitlines():
        if not line or line.startswith("#"):
            continue
        if line.startswith("  - ") and list_key:
            result.setdefault(list_key, []).append(line[4:].strip())
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if value == "":
            result[key] = []
            list_key = key
        else:
            result[key] = value
            list_key = None
    return result


def check() -> int:
    errors = []

    for name in SHARED_FILES:
        path = SHARED_DIR / name
        if not path.is_file():
            errors.append(f"missing shared file: {path}")
        elif not path.read_text(encoding="utf-8").strip():
            errors.append(f"empty shared file: {path}")

    contract = (SHARED_DIR / "pm-workbench-role-contract.md").read_text(encoding="utf-8")
    for required in [
        "安全红线 > 产研人工门禁 > 工具降级策略 > 专业技能执行",
        "check_stage_gate.py",
        "check_requirement_consistency.py",
        "check_figma_target.py",
        "execution_mode",
        "real_subagent",
        "role_switch",
        "config/knowledge-local.json",
        "pm-ai-experiment",
        "pm-ai-evaluation",
        "AI 实验",
        "人工需求确认",
        "统一能力路由矩阵",
        "direct",
        "delegated",
        "manual",
        "unavailable",
        "client_from",
        "client_to",
        "handoff_reason",
        "resume_instruction",
        "乐观一致性",
        "技术级并发锁",
        "Gemini API",
        "NotebookLM",
    ]:
        if required not in contract:
            errors.append(f"contract missing: {required}")

    if len(re.findall(r"PM_WORKBENCH_ROOT/rules/[a-z-]+\.md", contract)) != 5:
        errors.append("contract does not preserve the five-Rule boundary")
    if "三个校验器" not in contract and "check_figma_target.py" not in contract:
        errors.append("contract does not preserve the three-validator boundary")

    for name in AGENT_NAMES:
        path = AGENTS_DIR / f"{name}.md"
        if not path.is_file():
            errors.append(f"missing logical agent: {path}")
            continue
        text = path.read_text(encoding="utf-8")
        meta = frontmatter(text)
        for key in ("name", "description"):
            if not meta.get(key):
                errors.append(f"{name}: missing frontmatter {key}")
        if meta.get("name") != name:
            errors.append(f"{name}: frontmatter name mismatch: {meta.get('name')}")
        for section in REQUIRED_SECTIONS:
            if section not in text:
                errors.append(f"{name}: missing section {section}")
        plugin_path = AG_PLUGIN / "agents" / f"{name}.md"
        if not plugin_path.is_file():
            errors.append(f"missing plugin source agent: {plugin_path}")
            continue
        plugin_text = plugin_path.read_text(encoding="utf-8")
        plugin_meta = frontmatter(plugin_text)
        for key, expected in [
            ("name", name),
            ("mainAgent", "false"),
            ("subagent", "true"),
            ("model", "inherit"),
            ("commandExecutionPolicy", "sandbox"),
        ]:
            if plugin_meta.get(key) != expected:
                errors.append(f"{name}: plugin frontmatter {key}={plugin_meta.get(key)!r}, expected {expected!r}")
        for tool in ("view_file", "grep_search", "run_command"):
            if tool not in plugin_meta.get("tools", []):
                errors.append(f"{name}: plugin tools missing {tool}")
        if plugin_text.split("---\n", 2)[-1].strip() != text.split("---\n", 2)[-1].strip():
            errors.append(f"{name}: plugin body differs from logical agent body")

    sync_script = (REPO_ROOT / "adapters" / "antigravity" / "sync_plugin.py").read_text(encoding="utf-8")
    for needle in ("CORE_AGENTS", "SHARED_AGENT_FILES", "_shared", "Agents bundled"):
        if needle not in sync_script:
            errors.append(f"sync_plugin.py missing agent support: {needle}")

    plugin_json = json.loads((REPO_ROOT / "adapters" / "antigravity" / "pm-workbench" / "plugin.json").read_text())
    if plugin_json.get("version") != "0.2.0":
        errors.append(f"plugin source version {plugin_json.get('version')} != 0.2.0")

    for name in ("pm_master", "pm_review", "pm_knowledge"):
        path = CODEX_AGENTS / f"{name}.toml"
        if not path.is_file():
            errors.append(f"missing Codex agent file: {path}")
            continue
        text = path.read_text(encoding="utf-8")
        if f'name = "{name}"' not in text:
            errors.append(f"{path}: missing/incorrect name")
        for key in ("description", "developer_instructions"):
            if key not in text:
                errors.append(f"{path}: missing {key}")
        if "pm-workbench-role-contract.md" not in text:
            errors.append(f"{path}: missing shared contract reference")
        if "handoff" not in text.lower():
            errors.append(f"{path}: missing handoff instruction")

    if errors:
        print("FAIL: Agent configuration validation failed")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS: Agent configuration static validation")
    print(f"  logical agents: {len(AGENT_NAMES)}")
    print(f"  shared files: {len(SHARED_FILES)}")
    print(f"  Codex agent templates: {len(list(CODEX_AGENTS.glob('*.toml')))}")
    print("  Antigravity plugin agent sources: 7")
    return 0


if __name__ == "__main__":
    sys.exit(check())
