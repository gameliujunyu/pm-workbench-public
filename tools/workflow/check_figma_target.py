#!/usr/bin/env python3
"""Read-only Figma external asset identity & write-authorization validator (AG-05.5.7).

Zero external dependencies (parses simple 2-level product.yaml natively).
Exit codes:
  0 = ALLOW
  2 = BLOCK (unauthorized, unbound, mismatched, test->prod, or disconnected)
  3 = INVALID (malformed product.yaml)
  4 = CONFIRM_REQUIRED (MCP lacks stable fileKey or write_policy=confirm_each_write)
"""

import argparse
import json
import os
import re
import sys

VALID_ENVS = {"test", "production"}
VALID_POLICIES = {"bound_only", "confirm_each_write", "disabled"}


def strip_comment(val: str) -> str:
    in_q = None
    for i, ch in enumerate(val):
        if ch in ('"', "'"):
            if in_q is None:
                in_q = ch
            elif in_q == ch:
                in_q = None
        elif ch == "#" and in_q is None:
            return val[:i].strip()
    return val.strip()


def parse_val(raw: str):
    v = strip_comment(raw)
    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
        return v[1:-1]
    if v.lower() == "true":
        return True
    if v.lower() == "false":
        return False
    return v


def parse_product_yaml(path: str) -> dict:
    data = {}
    section = None
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            indent = len(line) - len(line.lstrip(" "))
            if ":" not in stripped:
                continue
            k, v = stripped.split(":", 1)
            k = k.strip()
            v = v.strip()
            if indent == 0:
                if v == "" or v.startswith("#"):
                    section = k
                    data[section] = {}
                else:
                    section = None
                    data[k] = parse_val(v)
            elif section is not None:
                data[section][k] = parse_val(v)
    return data


def check_target(
    product_yaml_path: str,
    connected: bool,
    actual_file_key: str,
    actual_file_name: str,
    task_env: str,
    stage_gate_decision: str,
):
    # 1. Stage gate must be ALLOW first
    if stage_gate_decision != "ALLOW":
        return (
            "BLOCK",
            [f"产研阶段准入未通过（当前={stage_gate_decision}），禁止调用 Figma 设计工具"],
            {"stage_gate": stage_gate_decision},
            2,
        )

    # 2. product.yaml existence
    if not product_yaml_path or not os.path.isfile(product_yaml_path):
        return (
            "BLOCK",
            ["工作区缺少 product.yaml，不得默认获得外部设计资产写入授权（可执行合法文字降级）"],
            {"product_yaml": product_yaml_path},
            2,
        )

    cfg = parse_product_yaml(product_yaml_path)
    for req in ("schema_version", "product_id", "product_name", "environment"):
        if not cfg.get(req):
            return "INVALID", [f"product.yaml 缺少必填字段: {req}"], {"product_yaml": product_yaml_path}, 3

    env = cfg.get("environment")
    if env not in VALID_ENVS:
        return "INVALID", [f"product.yaml 非法 environment: {env}"], {}, 3

    figma = cfg.get("figma")
    if not isinstance(figma, dict):
        return "INVALID", ["product.yaml 缺少 figma 配置块"], {}, 3

    enabled = figma.get("enabled")
    policy = figma.get("write_policy", "bound_only")
    bound_key = str(figma.get("file_key", "") or "").strip()
    bound_name = str(figma.get("file_name", "") or "").strip()

    if policy not in VALID_POLICIES:
        return "INVALID", [f"product.yaml 非法 write_policy: {policy}"], {}, 3

    details = {
        "product_id": cfg.get("product_id"),
        "product_env": env,
        "task_env": task_env,
        "figma_enabled": enabled,
        "write_policy": policy,
        "bound_file_key": bound_key or None,
        "bound_file_name": bound_name or None,
        "actual_file_key": actual_file_key or None,
        "actual_file_name": actual_file_name or None,
        "connected": connected,
    }

    # 3. Authorization & environment isolation
    if enabled is not True or policy == "disabled":
        return "BLOCK", ["product.yaml 未启用 Figma 写入授权（enabled=false 或 write_policy=disabled）"], details, 2

    if task_env == "test" and env == "production":
        return "BLOCK", ["禁止将测试任务（task_env=test）写入正式产品（environment=production）Figma 文件"], details, 2

    if not bound_key:
        return "BLOCK", ["product.yaml 未绑定稳定的 figma.file_key，禁止默认写入当前连接文件"], details, 2

    if not connected:
        return "BLOCK", ["Figma 未连接（已过阶段准入，可按规则输出本地临时文字设计方案）"], details, 2

    # 4. Identity check
    if not actual_file_key:
        return (
            "CONFIRM_REQUIRED",
            ["当前 MCP 未返回稳定 file_key，无法完成精确身份匹配；须向用户报告能力限制并确认连接文件与写入范围"],
            details,
            4,
        )

    if actual_file_key != bound_key:
        return (
            "BLOCK",
            [
                f"Figma 文件标识不匹配：绑定 {bound_key}（{bound_name}），实际连接 {actual_file_key}（{actual_file_name}）；禁止写入且禁止自动改绑"
            ],
            details,
            2,
        )

    if policy == "confirm_each_write":
        return "CONFIRM_REQUIRED", ["write_policy=confirm_each_write：文件身份匹配，写入前需用户逐次确认"], details, 4

    notes = ["Figma 文件稳定标识匹配且写入授权通过"]
    if bound_name and actual_file_name and bound_name != actual_file_name:
        notes.append(f"提示：文件已重命名（绑定名 '{bound_name}' -> 当前 '{actual_file_name}'），稳定 file_key 一致，允许写入")
    return "ALLOW", notes, details, 0


def main():
    parser = argparse.ArgumentParser(description="Figma external asset identity & authorization check")
    parser.add_argument("--product-yaml", default="", help="Path to workspace product.yaml")
    parser.add_argument("--connected", choices=("true", "false"), default="true")
    parser.add_argument("--actual-file-key", default="", help="Connected Figma fileKey from MCP")
    parser.add_argument("--actual-file-name", default="", help="Connected Figma fileName from MCP")
    parser.add_argument("--task-env", choices=("test", "production"), default="production")
    parser.add_argument("--stage-gate-decision", choices=("ALLOW", "BLOCK", "INVALID"), default="ALLOW")
    args = parser.parse_args()

    decision, reasons, details, code = check_target(
        args.product_yaml,
        args.connected == "true",
        args.actual_file_key.strip(),
        args.actual_file_name.strip(),
        args.task_env,
        args.stage_gate_decision,
    )
    print(json.dumps({"decision": decision, "reasons": reasons, "details": details}, ensure_ascii=False, indent=2))
    sys.exit(code)


if __name__ == "__main__":
    main()
