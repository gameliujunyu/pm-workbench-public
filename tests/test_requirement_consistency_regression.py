#!/usr/bin/env python3
"""12-case regression suite for AG-05.5.5 (incremental requirement iteration & consistency)."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONSISTENCY = os.path.join(REPO, "tools", "workflow", "check_requirement_consistency.py")
GATE_CHECKER = os.path.join(REPO, "tools", "workflow", "check_stage_gate.py")


def make_req_md(version, rules_rows, ac_lines=("AC-01", "AC-02")):
    header = (
        f"# REQ-300 需求说明\n"
        f"- **任务编号**：REQ-300\n"
        f"- **版本**：{version}\n\n"
        f"## 结构化业务规则清单\n"
        f"| 规则编号 | 规则名称 | 规则内容 | 确认状态 | 确认依据 | 最近变更版本 | 关联 PRD 条款 | 关联验收标准 |\n"
        f"|---|---|---|---|---|---|---|---|\n"
    )
    body = "\n".join(rules_rows) + "\n\n## 编号验收条件 AC\n" + "\n".join(f"- **{a}**：验证行为" for a in ac_lines) + "\n"
    return header + body


def make_prd_md(version, br_refs):
    refs = "、".join(br_refs)
    return f"# 虚构工单需求 PRD\n需求编号：REQ-300　版本：{version}\n\n## 功能需求\n依据规则 {refs} 实现。\n"


def make_status_md(version, pending_str, gate_str="待产品负责人评审"):
    return (
        f"# REQ-300 状态\n"
        f"- **任务编号**：REQ-300\n"
        f"- **当前阶段**：需求分析中\n"
        f"- **门禁状态**：{gate_str}\n"
        f"- **待确认事项**：{pending_str}\n"
        f"- **成果版本**：PRD {version}\n"
    )


def run_consistency(task_dir, extra=()):
    cmd = [sys.executable, CONSISTENCY, "--task-dir", task_dir, *extra]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


def save_snapshot(task_dir, out_path):
    p = subprocess.run([sys.executable, CONSISTENCY, "--task-dir", task_dir, "--snapshot"], capture_output=True, text=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(p.stdout)


class RequirementConsistencyRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pm-req-ag0555-")
        self.snap = os.path.join(self.tmp, "snapshot.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_task(self, req_txt, prd_txt, status_txt):
        with open(os.path.join(self.tmp, "requirement.md"), "w", encoding="utf-8") as f:
            f.write(req_txt)
        with open(os.path.join(self.tmp, "PRD.md"), "w", encoding="utf-8") as f:
            f.write(prd_txt)
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write(status_txt)

    def test_01_initial_creation_passes(self):
        rows = ["| BR-001 | 必填校验 | 原因必填 | 待确认 | 待确认 | v0.1 | | |"]
        self._write_task(make_req_md("v0.1", rows), make_prd_md("v0.1", []), make_status_md("v0.1", "1 项待确认"))
        rc, res = run_consistency(self.tmp)
        self.assertEqual(rc, 0)
        self.assertEqual(res["status"], "PASS")

    def test_02_two_round_confirmation_of_6_rules(self):
        # Round 1: confirm 1,2; 3..6 pending
        r1 = [
            f"| BR-00{i} | 规则{i} | 内容{i} | 已确认 | 第1轮确认 | v0.2 | PRD §4 | AC-01 |"
            for i in (1, 2)
        ] + [
            f"| BR-00{i} | 规则{i} | 内容{i} | 待确认 | 待确认 | v0.1 | | |"
            for i in (3, 4, 5, 6)
        ]
        self._write_task(make_req_md("v0.2", r1), make_prd_md("v0.2", ["BR-001", "BR-002"]), make_status_md("v0.2", "4 项待确认"))
        rc1, _ = run_consistency(self.tmp)
        self.assertEqual(rc1, 0)
        save_snapshot(self.tmp, self.snap)

        # Round 2: confirm 3..6 while keeping 1,2 intact
        r2 = [
            f"| BR-00{i} | 规则{i} | 内容{i} | 已确认 | 第1轮确认 | v0.2 | PRD §4 | AC-01 |"
            for i in (1, 2)
        ] + [
            f"| BR-00{i} | 规则{i} | 内容{i} | 已确认 | 第2轮确认 | v0.3 | PRD §4 | AC-02 |"
            for i in (3, 4, 5, 6)
        ]
        self._write_task(
            make_req_md("v0.3", r2),
            make_prd_md("v0.3", [f"BR-00{i}" for i in range(1, 7)]),
            make_status_md("v0.3", "无"),
        )
        rc2, _ = run_consistency(self.tmp, ("--baseline-json", self.snap))
        self.assertEqual(rc2, 0)

    def test_03_cross_session_round1_1_2_round2_3_to_6(self):
        # Covered identically by snapshot-based cross-session persistence
        self.test_02_two_round_confirmation_of_6_rules()

    def test_04_new_session_without_history_preserves_disk_confirmed_rules(self):
        # Disk already has BR-001..002 confirmed; new session tries to downgrade BR-001 -> fails
        base_rows = [
            "| BR-001 | 规则1 | 内容1 | 已确认 | 历史确认 | v0.2 | PRD §4 | AC-01 |",
            "| BR-002 | 规则2 | 内容2 | 待确认 | 待确认 | v0.2 | | |",
        ]
        self._write_task(make_req_md("v0.2", base_rows), make_prd_md("v0.2", ["BR-001"]), make_status_md("v0.2", "1 项待确认"))
        save_snapshot(self.tmp, self.snap)

        bad_rows = [
            "| BR-001 | 规则1 | 内容1 | 待确认 | 遗忘 | v0.3 | | |",
            "| BR-002 | 规则2 | 内容2 | 已确认 | 本轮确认 | v0.3 | PRD §4 | AC-02 |",
        ]
        self._write_task(make_req_md("v0.3", bad_rows), make_prd_md("v0.3", ["BR-002"]), make_status_md("v0.3", "1 项待确认"))
        rc, res = run_consistency(self.tmp, ("--baseline-json", self.snap))
        self.assertEqual(rc, 2)
        self.assertIn("回退", " ".join(res["reasons"]))

    def test_05_adding_new_rule_does_not_affect_existing_confirmed(self):
        base_rows = ["| BR-001 | 规则1 | 内容1 | 已确认 | 用户确认 | v0.2 | PRD §4 | AC-01 |"]
        self._write_task(make_req_md("v0.2", base_rows), make_prd_md("v0.2", ["BR-001"]), make_status_md("v0.2", "无"))
        save_snapshot(self.tmp, self.snap)

        new_rows = base_rows + ["| BR-002 | 新增规则 | 新增内容 | 待确认 | 待确认 | v0.3 | | |"]
        self._write_task(make_req_md("v0.3", new_rows), make_prd_md("v0.3", ["BR-001"]), make_status_md("v0.3", "1 项待确认"))
        rc, _ = run_consistency(self.tmp, ("--baseline-json", self.snap))
        self.assertEqual(rc, 0)

    def test_06_explicit_user_modification_of_confirmed_rule_controlled(self):
        base_rows = ["| BR-001 | 规则1 | 原内容 | 已确认 | 第1轮确认 | v0.2 | PRD §4 | AC-01 |"]
        self._write_task(make_req_md("v0.2", base_rows), make_prd_md("v0.2", ["BR-001"]), make_status_md("v0.2", "无"))
        save_snapshot(self.tmp, self.snap)

        mod_rows = ["| BR-001 | 规则1 | 新内容 | 待变更确认 | 用户第2轮要求变更 | v0.3 | PRD §4 | AC-01 |"]
        self._write_task(make_req_md("v0.3", mod_rows), make_prd_md("v0.3", ["BR-001"]), make_status_md("v0.3", "1 项待确认"))
        rc, _ = run_consistency(self.tmp, ("--baseline-json", self.snap))
        self.assertEqual(rc, 0)

    def test_07_unauthorized_deletion_of_confirmed_rule_fails(self):
        base_rows = [
            "| BR-001 | 规则1 | 内容1 | 已确认 | 用户确认 | v0.2 | PRD §4 | AC-01 |",
            "| BR-002 | 规则2 | 内容2 | 已确认 | 用户确认 | v0.2 | PRD §4 | AC-02 |",
        ]
        self._write_task(make_req_md("v0.2", base_rows), make_prd_md("v0.2", ["BR-001", "BR-002"]), make_status_md("v0.2", "无"))
        save_snapshot(self.tmp, self.snap)

        del_rows = ["| BR-002 | 规则2 | 内容2 | 已确认 | 用户确认 | v0.3 | PRD §4 | AC-02 |"]
        self._write_task(make_req_md("v0.3", del_rows), make_prd_md("v0.3", ["BR-002"]), make_status_md("v0.3", "无"))
        rc, res = run_consistency(self.tmp, ("--baseline-json", self.snap))
        self.assertEqual(rc, 2)
        self.assertIn("丢失", " ".join(res["reasons"]))

    def test_08_same_pending_count_but_rule_content_lost_or_tampered_fails(self):
        base_rows = [
            "| BR-001 | 规则1 | 关键约束A | 已确认 | 第1轮确认 | v0.2 | PRD §4 | AC-01 |",
            "| BR-002 | 规则2 | 内容2 | 待确认 | 待确认 | v0.2 | | |",
        ]
        self._write_task(make_req_md("v0.2", base_rows), make_prd_md("v0.2", ["BR-001"]), make_status_md("v0.2", "1 项待确认"))
        save_snapshot(self.tmp, self.snap)

        # Pending count still 1, but BR-001 content silently altered without 待变更确认 or basis/version change
        tampered = [
            "| BR-001 | 规则1 | 被篡改内容 | 已确认 | 第1轮确认 | v0.2 | PRD §4 | AC-01 |",
            "| BR-002 | 规则2 | 内容2 | 待确认 | 待确认 | v0.2 | | |",
        ]
        self._write_task(make_req_md("v0.2", tampered), make_prd_md("v0.2", ["BR-001"]), make_status_md("v0.2", "1 项待确认"))
        rc, res = run_consistency(self.tmp, ("--baseline-json", self.snap))
        self.assertEqual(rc, 2)
        self.assertIn("内容被修改", " ".join(res["reasons"]))

    def test_09_requirement_and_prd_rule_mismatch_fails(self):
        rows = ["| BR-001 | 规则1 | 内容1 | 已确认 | 用户确认 | v0.2 | PRD §4 | AC-01 |"]
        # PRD.md omits BR-001
        self._write_task(make_req_md("v0.2", rows), make_prd_md("v0.2", []), make_status_md("v0.2", "无"))
        rc, res = run_consistency(self.tmp)
        self.assertEqual(rc, 2)
        self.assertIn("PRD.md 未引用", " ".join(res["reasons"]))

    def test_10_concurrent_modification_detected_via_sha256(self):
        rows = ["| BR-001 | 规则1 | 内容1 | 待确认 | 待确认 | v0.1 | | |"]
        self._write_task(make_req_md("v0.1", rows), make_prd_md("v0.1", []), make_status_md("v0.1", "1 项待确认"))
        save_snapshot(self.tmp, self.snap)
        # Another session modifies requirement.md
        with open(os.path.join(self.tmp, "requirement.md"), "a", encoding="utf-8") as f:
            f.write("\n<!-- modified by another session -->\n")
        rc, res = run_consistency(self.tmp, ("--expected-hashes", self.snap))
        self.assertEqual(rc, 4)
        self.assertEqual(res["status"], "CONFLICT")

    def test_11_partial_multi_file_update_failure_detected(self):
        rows = ["| BR-001 | 规则1 | 内容1 | 已确认 | 用户确认 | v0.3 | PRD §4 | AC-01 |"]
        # requirement.md updated to v0.3, but PRD.md & status.md failed to update (still v0.2)
        self._write_task(make_req_md("v0.3", rows), make_prd_md("v0.2", ["BR-001"]), make_status_md("v0.2", "1 项待确认"))
        rc, res = run_consistency(self.tmp)
        self.assertEqual(rc, 2)
        self.assertIn("版本不一致", " ".join(res["reasons"]))

    def test_12_all_rules_confirmed_still_requires_human_review_gate(self):
        rows = ["| BR-001 | 规则1 | 内容1 | 已确认 | 用户确认 | v1.0 | PRD §4 | AC-01 |"]
        self._write_task(make_req_md("v1.0", rows), make_prd_md("v1.0", ["BR-001"]), make_status_md("v1.0", "无", "待产品负责人评审"))
        rc_cons, _ = run_consistency(self.tmp)
        self.assertEqual(rc_cons, 0)
        # Gate checker must still BLOCK entering 设计中 without human approval!
        p_gate = subprocess.run(
            [sys.executable, GATE_CHECKER, "--task-dir", self.tmp, "--target-stage", "设计中"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(p_gate.returncode, 2)
        self.assertEqual(json.loads(p_gate.stdout)["decision"], "BLOCK")


if __name__ == "__main__":
    unittest.main(verbosity=2)
