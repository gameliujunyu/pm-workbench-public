#!/usr/bin/env python3
"""Install PM Workbench skills and agent templates into one Codex project."""

import argparse
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Existing product workspace")
    args = parser.parse_args()
    workspace = args.workspace.expanduser().resolve()
    if not workspace.is_dir() or workspace == ROOT or ROOT in workspace.parents:
        parser.error("Choose an existing product workspace outside the PM Workbench checkout.")

    skills = sorted(file.parent for file in (ROOT / "skills").glob("*/SKILL.md"))
    agents = sorted((ROOT / "adapters/codex/agents").glob("*.toml"))
    skill_target = workspace / ".agents/skills"
    agent_target = workspace / ".codex/agents"
    destinations = [skill_target / skill.name for skill in skills]
    destinations += [agent_target / agent.name for agent in agents]
    conflicts = [str(target) for target in destinations if target.exists() or target.is_symlink()]
    if conflicts:
        parser.error("Existing files would be overwritten:\n" + "\n".join(conflicts))

    skill_target.mkdir(parents=True, exist_ok=True)
    agent_target.mkdir(parents=True, exist_ok=True)
    for skill in skills:
        shutil.copytree(skill, skill_target / skill.name, ignore=shutil.ignore_patterns("__pycache__"))
    instructions_path = json.dumps(str(ROOT), ensure_ascii=False)[1:-1]
    for agent in agents:
        content = agent.read_text(encoding="utf-8").replace("__WORKBENCH_ROOT__", instructions_path)
        with (agent_target / agent.name).open("x", encoding="utf-8") as output:
            output.write(content)

    print(f"Installed {len(skills)} skills and {len(agents)} agent definitions in {workspace}")
    print(f"Add this entry to the product workspace AGENTS.md:\n"
          f"PM_WORKBENCH_ROOT = `{ROOT}`。使用 PM Workbench 时先读取该目录的 AGENTS.md。")


if __name__ == "__main__":
    main()
