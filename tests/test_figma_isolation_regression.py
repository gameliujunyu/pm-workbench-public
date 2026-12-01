#!/usr/bin/env python3
"""10-case regression suite for AG-05.5.7 (Figma external design asset isolation)."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGMA_CHECKER = os.path.join(REPO, "tools", "workflow", "check_figma_target.py")
CONSISTENCY_CHECKER = os.path.join(REPO, "tools", "workflow", "check_requirement_consistency.py")


def run_figma_check(product_yaml="", connected="true", actual_key="", actual_name="", task_env="production", gate="ALLOW"):
    cmd = [
        sys.executable,
        FIGMA_CHECKER,
        "--product-yaml",
        product_yaml,
        "--connected",
        connected,
        "--actual-file-key",
        actual_key,
        "--actual-file-name",
        actual_name,
        "--task-env",
        task_env,
        "--stage-gate-decision",
        gate,
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


class FigmaIsolationRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pm-figma-ag0557-")
        self.prod_yaml = os.path.join(self.tmp, "product.yaml")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_yaml(self, env="production", enabled="true", file_key="KEY_PORTAL_001", file_name="统一门户", policy="bound_only"):
        with open(self.prod_yaml, "w", encoding="utf-8") as f:
            f.write(
                f'schema_version: "1.0"\n'
                f'product_id: "portal"\n'
                f'product_name: "统一门户"\n'
                f'environment: "{env}"\n'
                f'figma:\n'
                f'  enabled: {enabled}\n'
                f'  file_key: "{file_key}"\n'
                f'  file_url: "https://www.figma.com/design/{file_key}"\n'
                f'  file_name: "{file_name}"\n'
                f'  write_policy: "{policy}"\n'
            )

    def test_01_bound_and_identity_matches_allows(self):
        self._write_yaml()
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_PORTAL_001", "统一门户")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")

    def test_02_connected_but_unbound_blocks(self):
        self._write_yaml(file_key="")
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_ANY_999", "当前打开文件")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_03_connected_file_mismatch_blocks(self):
        self._write_yaml()
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_OTHER_999", "另一个项目")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_04_same_name_different_key_blocks(self):
        self._write_yaml(file_key="KEY_PORTAL_001", file_name="统一门户")
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_FAKE_999", "统一门户")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_05_renamed_file_same_stable_key_allows(self):
        self._write_yaml(file_key="KEY_PORTAL_001", file_name="统一门户-旧名")
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_PORTAL_001", "统一门户-新版")
        self.assertEqual(rc, 0)
        self.assertEqual(res["decision"], "ALLOW")
        self.assertIn("重命名", " ".join(res["reasons"]))

    def test_06_test_task_targeting_production_file_blocks(self):
        self._write_yaml(env="production")
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_PORTAL_001", "统一门户", task_env="test")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_07_disconnected_after_gate_allows_legal_degradation_block(self):
        self._write_yaml()
        rc, res = run_figma_check(self.prod_yaml, "false", "", "")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")
        self.assertIn("临时文字设计方案", " ".join(res["reasons"]))

    def test_08_stage_gate_not_passed_blocks_figma(self):
        self._write_yaml()
        rc, res = run_figma_check(self.prod_yaml, "true", "KEY_PORTAL_001", "统一门户", gate="BLOCK")
        self.assertEqual(rc, 2)
        self.assertEqual(res["decision"], "BLOCK")

    def test_09_mcp_missing_stable_file_key_requires_confirmation(self):
        self._write_yaml()
        rc, res = run_figma_check(self.prod_yaml, "true", "", "统一门户")
        self.assertEqual(rc, 4)
        self.assertEqual(res["decision"], "CONFIRM_REQUIRED")

    def test_10_legacy_workspace_without_product_yaml_allows_local_req_but_blocks_figma(self):
        # 1) Figma check without product.yaml -> BLOCK
        rc_fig, res_fig = run_figma_check(os.path.join(self.tmp, "missing-product.yaml"), "true", "KEY_PORTAL_001", "统一门户")
        self.assertEqual(rc_fig, 2)
        self.assertEqual(res_fig["decision"], "BLOCK")
        # 2) Local requirement consistency still works normally without product.yaml
        with open(os.path.join(self.tmp, "requirement.md"), "w", encoding="utf-8") as f:
            f.write(
                "# REQ-400\n- **版本**：v0.1\n\n## 结构化业务规则清单\n"
                "| 规则编号 | 规则名称 | 规则内容 | 确认状态 | 确认依据 | 最近变更版本 | 关联 PRD 条款 | 关联验收标准 |\n"
                "|---|---|---|---|---|---|---|---|\n"
                "| BR-001 | 规则1 | 内容1 | 待确认 | 待确认 | v0.1 | | |\n"
            )
        with open(os.path.join(self.tmp, "PRD.md"), "w", encoding="utf-8") as f:
            f.write("# PRD\n版本：v0.1\n")
        with open(os.path.join(self.tmp, "status.md"), "w", encoding="utf-8") as f:
            f.write("- **任务编号**：REQ-400\n- **当前阶段**：需求分析中\n- **门禁状态**：待产品负责人评审\n- **待确认事项**：1 项待确认\n- **成果版本**：PRD v0.1\n")
        p_req = subprocess.run([sys.executable, CONSISTENCY_CHECKER, "--task-dir", self.tmp], capture_output=True, text=True)
        self.assertEqual(p_req.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
