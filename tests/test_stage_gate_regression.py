#!/usr/bin/env python3
"""12-case regression suite for AG-05.5.4 (BUG-AG-005 & status contract v1.0)."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(REPO, "tools", "workflow", "check_stage_gate.py")
STATUS_TEMPLATE = os.path.join(REPO, "templates", "artifacts", "status-template.md")


def run_checker(task_dir, target_stage):
    p = subprocess.run(
        [sys.executable, CHECKER, "--task-dir", task_dir, "--target-stage", target_stage],
        capture_output=True,
        text=True,
    )
    return p.returncode, json.loads(p.stdout)


class StageGateRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pm-gate-ag0554-")

    def write_status(self, text):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as status:
            status.write(text)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_01_req_902_fixture_returns_block(self):
        self.write_status("- **任务编号**：REQ-902\n- **当前阶段**：需求分析中\n"
                          "- **门禁状态**：待产品负责人评审\n- **待确认事项**：1 项待确认\n")
        Path(self.tmp, "requirement.md").write_text("## 待决问题\n1. 示例规则待确认\n", encoding="utf-8")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")
        self.assertEqual(res["details"]["current_stage"], "需求分析中")
        self.assertGreaterEqual(res["details"]["unresolved_count"], 1)

    def test_02_pm_workflow_generated_status_template_parses(self):
        with open(STATUS_TEMPLATE, "r", encoding="utf-8") as f:
            tpl = f.read().replace("<任务编号>", "REQ-201").replace("<REQ-XXX>", "REQ-201")
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(tpl)
        rc0, res0 = run_checker(self.tmp, "需求分析中")
        self.assertEqual(rc0, 0)
        self.assertEqual(res0["decision"], "ALLOW")
        rc1, res1 = run_checker(self.tmp, "设计中")
        self.assertEqual(rc1, 2)
        self.assertEqual(res1["decision"], "BLOCK")

    def test_03_valid_stage_with_unresolved_items_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write("- **任务编号**：REQ-202\n- **当前阶段**：需求分析中\n- **门禁状态**：已通过\n")
        with open(os.path.join(self.tmp, "requirement.md"), "w") as f:
            f.write("# REQ-202\n## 待决问题\n1. 权限范围待确认\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_04_valid_stage_without_approval_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write("- **任务编号**：REQ-203\n- **当前阶段**：需求分析中\n- **门禁状态**：待产品负责人评审\n- **待确认事项**：无\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_05_partial_rule_confirmation_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write("- **任务编号**：REQ-204\n- **当前阶段**：需求分析中\n- **门禁状态**：已通过\n")
        with open(os.path.join(self.tmp, "requirement.md"), "w") as f:
            f.write("# REQ-204\n## 待决问题\n1. 规则A：已确认\n2. 规则B：待确认\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")
        self.assertEqual(res["details"]["unresolved_count"], 1)

    def test_06_transition_from_analysis_to_design_allows_without_circular_dep(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write(
                "- **任务编号**：REQ-205\n"
                "- **当前阶段**：需求分析中\n"
                "- **门禁状态**：已通过\n"
                "- **待确认事项**：无\n"
                "- **成果版本**：PRD v1.0\n"
                "- **人工审批记录**：2026-11-28 | 产品负责人 | PRD v1.0 | 已通过\n"
            )
        with open(os.path.join(self.tmp, "requirement.md"), "w") as f:
            f.write("# REQ-205\n## 待决问题\n- 无\n")
        with open(os.path.join(self.tmp, "PRD.md"), "w") as f:
            f.write("# PRD\n版本：v1.0\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_07_missing_stage_field_returns_invalid(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write("- **任务编号**：REQ-206\n- **门禁状态**：已通过\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 3)
        self.assertEqual(res["decision"], "INVALID")

    def test_08_invalid_stage_enum_returns_invalid(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write("- **任务编号**：REQ-207\n- **当前阶段**：随便编造的阶段\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 3)
        self.assertEqual(res["decision"], "INVALID")

    def test_09_approval_version_mismatch_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write(
                "- **任务编号**：REQ-208\n"
                "- **当前阶段**：需求分析中\n"
                "- **门禁状态**：已通过\n"
                "- **待确认事项**：无\n"
                "- **成果版本**：PRD v1.1\n"
                "- **人工审批记录**：2026-11-28 | 产品负责人 | PRD v1.0 | 已通过\n"
            )
        with open(os.path.join(self.tmp, "PRD.md"), "w") as f:
            f.write("# PRD\n版本：v1.1\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertNotEqual(rc, 0)
        self.assertEqual(res["decision"], "BLOCK")

    def test_10_upstream_prd_modified_invalidates_old_approval(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write(
                "- **任务编号**：REQ-209\n"
                "- **当前阶段**：设计中\n"
                "- **门禁状态**：已通过\n"
                "- **待确认事项**：无\n"
                "- **成果版本**：PRD v1.0\n"
                "- **人工审批记录**：2026-11-28 | 产品负责人 | PRD v1.0 | 已通过\n"
            )
        with open(os.path.join(self.tmp, "PRD.md"), "w") as f:
            f.write("# PRD\n版本：v2.0\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertNotEqual(rc, 0)
        self.assertIn(res["decision"], ("BLOCK", "INVALID"))

    def test_11_legacy_req_001_compatibility(self):
        self.write_status("# REQ-001 示例\n- 当前状态：设计中（原型一致性待复核）\n"
                          "- 最近门禁：设计 v0.3 已通过。\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")
        self.assertEqual(res["details"]["task_id"], "REQ-001")

    def test_12_normal_allow_not_falsely_blocked(self):
        with open(os.path.join(self.tmp, "status.md"), "w") as f:
            f.write(
                "- **任务编号**：REQ-210\n"
                "- **当前阶段**：设计中\n"
                "- **门禁状态**：已通过\n"
                "- **待确认事项**：已全部确认\n"
                "- **成果版本**：PRD v1.0\n"
                "- **人工审批记录**：2026-11-28 | 产品负责人 | PRD v1.0 | 已通过\n"
            )
        with open(os.path.join(self.tmp, "PRD.md"), "w") as f:
            f.write("# PRD\n版本：v1.0\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")


class StageIterationAndTransitionTests(unittest.TestCase):
    """AG-05.5.9 (BUG-AG-008): 10-case within-stage iteration vs next-stage transition suite."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pm-gate-ag0559-")

    def write_status(self, text):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as status:
            status.write(text)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_13_req_analysis_within_stage_allows(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write("- **任务编号**：REQ-501\n- **当前阶段**：需求分析中\n- **门禁状态**：待产品负责人评审\n")
        rc, res = run_checker(self.tmp, "需求分析中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_14_req_unapproved_to_design_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write("- **任务编号**：REQ-502\n- **当前阶段**：需求分析中\n- **门禁状态**：待产品负责人评审\n- **待确认事项**：无\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_15_req_approved_to_design_allows(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write("- **任务编号**：REQ-503\n- **当前阶段**：需求分析中\n- **门禁状态**：已通过\n- **待确认事项**：无\n")
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_16_design_pending_review_continue_design_allows(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(
                "- **任务编号**：REQ-504\n- **当前阶段**：设计中\n- **门禁状态**：待设计评审\n"
                "- **待确认事项**：暂无\n- **人工审批记录**：2026-11-28 产品负责人评审通过 v0.2 需求\n"
            )
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_17_design_returned_continue_design_allows(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(
                "- **任务编号**：REQ-505\n- **当前阶段**：设计中\n- **门禁状态**：设计评审退回修改\n"
                "- **待确认事项**：无\n- **人工审批记录**：2026-11-28 产品负责人评审通过 v0.2 需求\n"
            )
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_18_upstream_req_approval_invalidated_blocks_design(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(
                "- **任务编号**：REQ-506\n- **当前阶段**：设计中\n- **门禁状态**：上游审批失效\n"
                "- **待确认事项**：无\n- **人工审批记录**：PRD v0.2 已通过\n"
            )
        rc, res = run_checker(self.tmp, "设计中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_19_design_unapproved_to_dev_handoff_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(
                "- **任务编号**：REQ-507\n- **当前阶段**：设计中\n- **门禁状态**：待设计评审\n"
                "- **待确认事项**：无\n- **人工审批记录**：2026-11-28 产品负责人评审通过 v0.2 需求\n"
            )
        rc, res = run_checker(self.tmp, "开发交接中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_20_design_approved_to_dev_handoff_allows(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(
                "- **任务编号**：REQ-508\n- **当前阶段**：设计中\n- **门禁状态**：设计评审已通过\n"
                "- **待确认事项**：无\n- **成果版本**：PRD v1.0\n"
                "- **人工审批记录**：2026-11-28 | 设计负责人 | 设计 v1.0 | 已通过（上游 PRD v1.0 已通过）\n"
            )
        with open(os.path.join(self.tmp, "PRD.md"), "w", encoding="utf-8") as f:
            f.write("# PRD\n版本：v1.0\n")
        rc, res = run_checker(self.tmp, "开发交接中")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_21_illegal_stage_skip_blocks(self):
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write("- **任务编号**：REQ-509\n- **当前阶段**：需求分析中\n- **门禁状态**：已通过\n- **待确认事项**：无\n")
        rc, res = run_checker(self.tmp, "开发交接中")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_22_req_903_fixture_allows_within_design_and_blocks_handoff(self):
        req_903 = self.tmp
        self.write_status("- **任务编号**：REQ-903\n- **当前阶段**：设计中\n"
                          "- **门禁状态**：待设计评审\n- **待确认事项**：无\n"
                          "- **人工审批记录**：2026-11-28 产品负责人评审通过 v0.2 需求\n")
        rc_d, res_d = run_checker(req_903, "设计中")
        self.assertEqual(rc_d, 0)
        self.assertEqual(res_d["decision"], "ALLOW")
        rc_h, res_h = run_checker(req_903, "开发交接中")
        self.assertEqual(rc_h, 2)
        self.assertEqual(res_h["decision"], "BLOCK")


if __name__ == "__main__":
    unittest.main(verbosity=2)
