#!/usr/bin/env python3
"""Build and sync the pm-workbench Antigravity plugin from PM_WORKBENCH_ROOT."""

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO_ROOT = str(Path(__file__).resolve().parents[2])
PLUGIN_SRC = os.path.join(REPO_ROOT, "adapters", "antigravity", "pm-workbench")
TARGET_DIR = os.path.expanduser("~/.gemini/config/plugins/pm-workbench")
CORE_SKILLS = [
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
CORE_AGENTS = [
    "pm-master",
    "pm-planning",
    "pm-requirement",
    "pm-design",
    "pm-review",
    "pm-acceptance",
    "pm-knowledge",
]
SHARED_AGENT_FILES = [
    "pm-workbench-role-contract.md",
    "handoff-envelope.md",
    "codex-agent-generation.md",
]


def validate_source():
    manifest_path = os.path.join(PLUGIN_SRC, "plugin.json")
    rules_path = os.path.join(PLUGIN_SRC, "rules", "AGENTS.md")
    if not os.path.isfile(manifest_path):
        raise RuntimeError(f"Missing plugin.json at {manifest_path}")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    if manifest.get("name") != "pm-workbench":
        raise RuntimeError(f"Unexpected plugin name: {manifest.get('name')}")
    if not os.path.isfile(rules_path):
        raise RuntimeError(f"Missing rules/AGENTS.md at {rules_path}")
    with open(rules_path, "r", encoding="utf-8") as f:
        if f.read().lstrip().startswith("---"):
            raise RuntimeError("Plugin rules/AGENTS.md must not contain YAML frontmatter")
    for skill in CORE_SKILLS:
        skill_md = os.path.join(REPO_ROOT, "skills", skill, "SKILL.md")
        if not os.path.isfile(skill_md):
            raise RuntimeError(f"Missing core skill: {skill_md}")
    for shared_name in SHARED_AGENT_FILES:
        shared_path = os.path.join(REPO_ROOT, "agents", "_shared", shared_name)
        if not os.path.isfile(shared_path):
            raise RuntimeError(f"Missing shared agent file: {shared_path}")
    for agent in CORE_AGENTS:
        agent_md = os.path.join(REPO_ROOT, "agents", f"{agent}.md")
        if not os.path.isfile(agent_md):
            raise RuntimeError(f"Missing core agent: {agent_md}")
        plugin_agent = Path(PLUGIN_SRC, "agents", f"{agent}.md")
        if not plugin_agent.is_file():
            raise RuntimeError(f"Missing Antigravity agent metadata: {plugin_agent}")
    return manifest


def is_installed_plugin():
    target = Path(TARGET_DIR)
    marker = target / "plugin.json"
    if target.is_symlink() or marker.is_symlink() or not marker.is_file():
        return False
    try:
        return json.loads(marker.read_text(encoding="utf-8")).get("name") == "pm-workbench"
    except (ValueError, OSError, AttributeError):
        return False


def build_plugin(target):
    target.joinpath("rules").mkdir(parents=True)
    target.joinpath("skills").mkdir()
    target.joinpath("agents", "_shared").mkdir(parents=True)

    shutil.copy2(Path(PLUGIN_SRC, "plugin.json"), target / "plugin.json")
    rules = Path(PLUGIN_SRC, "rules", "AGENTS.md").read_text(encoding="utf-8")
    rules = rules.replace("PM_WORKBENCH_ROOT/", Path(REPO_ROOT).as_posix() + "/")
    rules = f"本安装的 PM_WORKBENCH_ROOT 为 `{REPO_ROOT}`。\n\n{rules}"
    target.joinpath("rules", "AGENTS.md").write_text(rules, encoding="utf-8")

    for skill in CORE_SKILLS:
        shutil.copytree(
            Path(REPO_ROOT, "skills", skill),
            target / "skills" / skill,
            ignore=shutil.ignore_patterns(".DS_Store", "__pycache__"),
        )

    for name in SHARED_AGENT_FILES:
        shutil.copy2(Path(REPO_ROOT, "agents", "_shared", name), target / "agents" / "_shared" / name)
    for agent in CORE_AGENTS:
        name = f"{agent}.md"
        shared_agent = Path(REPO_ROOT, "agents", name).read_text(encoding="utf-8")
        plugin_agent = Path(PLUGIN_SRC, "agents", name).read_text(encoding="utf-8")
        metadata = plugin_agent.split("---", 2)[1]
        body = shared_agent.split("---", 2)[2]
        target.joinpath("agents", name).write_text(f"---{metadata}---{body}", encoding="utf-8")


def sync_to_target(allow_overwrite: bool):
    manifest = validate_source()
    target = Path(TARGET_DIR)
    exists = os.path.lexists(target)
    if exists and not allow_overwrite:
        print(f"[ABORT] Target already exists: {target}. Use --update to overwrite.", file=sys.stderr)
        return 2
    if exists and not is_installed_plugin():
        print(f"[ABORT] Target is not a PM Workbench installation: {target}", file=sys.stderr)
        return 2

    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".pm-workbench-", dir=target.parent) as scratch:
        candidate = Path(scratch, "candidate")
        previous = Path(scratch, "previous")
        build_plugin(candidate)
        if exists:
            target.rename(previous)
        try:
            candidate.rename(target)
        except OSError:
            if exists:
                previous.rename(target)
            raise

    print(f"[OK] Synced pm-workbench v{manifest.get('version')} -> {target}")
    print(f"[OK] Skills bundled ({len(CORE_SKILLS)}): {', '.join(CORE_SKILLS)}")
    print(f"[OK] Agents bundled ({len(CORE_AGENTS)}): {', '.join(CORE_AGENTS)}")
    return 0


def uninstall():
    if not os.path.lexists(TARGET_DIR):
        print(f"[INFO] Plugin not installed at {TARGET_DIR}")
        return 0
    if not is_installed_plugin():
        print(f"[ABORT] Target is not a PM Workbench installation: {TARGET_DIR}", file=sys.stderr)
        return 2
    shutil.rmtree(TARGET_DIR)
    print(f"[OK] Removed {TARGET_DIR}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Manage local pm-workbench Antigravity plugin")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="Validate plugin source without writing")
    group.add_argument("--install", action="store_true", help="Install plugin (fails if target exists)")
    group.add_argument("--update", action="store_true", help="Update existing installed plugin")
    group.add_argument("--uninstall", action="store_true", help="Remove installed plugin directory")
    parser.add_argument("--target", type=Path, help="Override the plugin directory")
    args = parser.parse_args()

    global TARGET_DIR
    target = args.target or Path(TARGET_DIR)
    target = target.expanduser().absolute()
    checked_target = target.resolve()
    source = Path(REPO_ROOT)
    if checked_target == source or checked_target in source.parents or source in checked_target.parents:
        parser.error("Choose a plugin target outside the PM Workbench checkout.")
    TARGET_DIR = str(target)

    if args.check:
        m = validate_source()
        print(f"[PASS] Source valid: {m['name']} v{m['version']} ({len(CORE_SKILLS)} skills)")
        return 0
    if args.install:
        return sync_to_target(allow_overwrite=False)
    if args.update:
        return sync_to_target(allow_overwrite=True)
    if args.uninstall:
        return uninstall()
    return 1


if __name__ == "__main__":
    sys.exit(main())
