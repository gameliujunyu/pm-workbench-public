#!/usr/bin/env python3
"""Read-only, fail-closed stage admission validator for PM Workbench tasks (AG-05.5.9).

Distinguishes three operation classes cleanly:
  1. Within-stage iteration (target == current)
  2. Advancing to next stage (target == current + 1)
  3. Returning to upstream stage (target < current)

Separates current-stage exit gate (`门禁状态`) from upstream approval history (`人工审批记录`).
Note: Auxiliary validation script (not a runtime-enforced hook).

Exit codes:
  0 = ALLOW
  2 = BLOCK
  3 = INVALID
"""

import argparse
import json
import os
import re
import sys

STAGES = ["需求分析中", "设计中", "开发交接中", "实现中", "验证中", "已验收"]
STAGE_IDX = {s: i for i, s in enumerate(STAGES)}

TASK_ID_RE = re.compile(r"\b((?:REQ|MOD)-\d+)\b", re.I)
PRD_VER_RE = re.compile(r"(?:PRD[^v\n]{0,10}|版本[：:]\s*)(v\d+\.\d+(?:\.\d+)?)", re.I)
RESOLVED_RE = re.compile(r"(?:[：:]\s*|（|\(|^\[x\]\s*)(?:已确认|已关闭|已解决)|(?:已确认|已关闭|已解决)\s*(?:）|\)|$)")
BAD_GATE_WORDS = ("待", "未通过", "退回", "阻塞", "驳回", "暂无", "失效")


def emit(decision: str, reasons: list, details: dict, code: int):
    print(json.dumps({"decision": decision, "reasons": reasons, "details": details}, ensure_ascii=False, indent=2))
    sys.exit(code)


def parse_kv_fields(text: str) -> dict:
    fields = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("-"):
            continue
        body = line.lstrip("-").strip()
        m = re.match(r"^\*{0,2}([^：:*]+?)\*{0,2}\s*[：:]\s*(.+)$", body)
        if m:
            fields[m.group(1).strip()] = m.group(2).strip()
    return fields


def extract_strict_stage(raw_status: str):
    cleaned = raw_status.strip()
    for s in STAGES:
        if cleaned == s or cleaned.startswith(s + "（") or cleaned.startswith(s + "(") or cleaned.startswith(s + " "):
            return s
    return None


def find_unresolved_items(req_path: str) -> list:
    if not os.path.isfile(req_path):
        return []
    with open(req_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    unresolved = []
    in_pending_sec = False
    for line in lines:
        s = line.strip()
        if s.startswith("#"):
            in_pending_sec = any(k in s for k in ("待确认", "待决"))
            continue
        if s.startswith("- [ ]"):
            unresolved.append(s)
        elif in_pending_sec and (s.startswith("- ") or re.match(r"^\d+\.", s)):
            plain = s.replace("**", "").strip()
            if plain in ("- 无", "- 暂无", "- 0"):
                continue
            if not RESOLVED_RE.search(plain):
                unresolved.append(s)
    return unresolved


def is_gate_passed(text: str) -> bool:
    if not text:
        return False
    if any(bad in text for bad in BAD_GATE_WORDS):
        return False
    return "通过" in text


def has_valid_upstream_approval(approval_record: str, gate_record: str, c_idx: int) -> bool:
    """Check whether upstream prerequisite approval is valid for stage c_idx >= 1."""
    # Explicit invalidation in either field always blocks
    if any(inv in f"{gate_record} {approval_record}" for inv in ("上游审批失效", "需求审批失效", "需求已变更")):
        return False
    if approval_record:
        if any(bad in approval_record for bad in ("未通过", "退回", "阻塞", "驳回", "暂无", "失效")):
            return False
        if "通过" in approval_record:
            return True
    # Legacy compatibility (e.g., REQ-001 has `最近门禁：[设计 v0.3](design.md) 已通过。` without 人工审批记录)
    if gate_record and is_gate_passed(gate_record):
        return True
    return False


def check_gate(task_dir: str, target_stage: str):
    if target_stage not in STAGE_IDX:
        return "INVALID", [f"未知目标阶段: {target_stage}"], {}, 3

    status_path = os.path.join(task_dir, "status.md")
    if not os.path.isfile(status_path):
        return "INVALID", [f"缺少状态文件: {status_path}"], {}, 3

    with open(status_path, "r", encoding="utf-8") as f:
        status_text = f.read()

    fields = parse_kv_fields(status_text)

    # 1. Task ID check
    task_id_raw = fields.get("任务编号", "")
    m_id = TASK_ID_RE.search(task_id_raw) or TASK_ID_RE.search(status_text.splitlines()[0] if status_text else "")
    if not m_id:
        return "INVALID", ["status.md 缺少合法的任务编号（如 REQ-xxx / MOD-xxx）"], {}, 3
    task_id = m_id.group(1).upper()

    # 2. Current stage check (strict enum)
    raw_stage = fields.get("当前阶段") or fields.get("当前状态")
    if not raw_stage:
        return "INVALID", ["status.md 缺少「当前阶段」或「当前状态」字段"], {"task_id": task_id}, 3

    current_stage = extract_strict_stage(raw_stage)
    if not current_stage:
        return "INVALID", [f"非法阶段枚举值: {raw_stage}"], {"task_id": task_id}, 3

    gate_record = fields.get("门禁状态") or fields.get("最近门禁") or fields.get("需求门禁") or ""
    approval_record = fields.get("人工审批记录") or ""
    pending_field = fields.get("待确认事项") or ""
    artifact_ver_field = fields.get("成果版本") or ""

    req_path = os.path.join(task_dir, "requirement.md")
    prd_path = os.path.join(task_dir, "PRD.md")
    unresolved_req = find_unresolved_items(req_path)

    c_idx = STAGE_IDX[current_stage]
    t_idx = STAGE_IDX[target_stage]

    if t_idx == c_idx:
        op_type = "within_stage_iteration"
    elif t_idx == c_idx + 1:
        op_type = "advance_next_stage"
    elif t_idx > c_idx + 1:
        op_type = "illegal_stage_skip"
    else:
        op_type = "return_upstream"

    details = {
        "task_id": task_id,
        "task_dir": task_dir,
        "current_stage": current_stage,
        "target_stage": target_stage,
        "operation_type": op_type,
        "gate_record": gate_record or None,
        "approval_record": approval_record or None,
        "artifact_version": artifact_ver_field or None,
        "unresolved_count": len(unresolved_req),
    }

    reasons = []

    # Check PRD version consistency & upstream approval invalidation whenever PRD.md exists and c_idx >= 1 or t_idx >= 1
    if os.path.isfile(prd_path) and (c_idx >= 1 or t_idx >= 1):
        with open(prd_path, "r", encoding="utf-8") as f:
            prd_head = f.read(1000)
        m_prd_v = PRD_VER_RE.search(prd_head)
        prd_ver = m_prd_v.group(1).lower() if m_prd_v else None

        m_art_v = PRD_VER_RE.search(artifact_ver_field)
        art_ver = m_art_v.group(1).lower() if m_art_v else None

        # Check approval PRD version against current PRD.md version
        m_app_v = PRD_VER_RE.search(approval_record) or PRD_VER_RE.search(gate_record)
        app_ver = m_app_v.group(1).lower() if m_app_v else None

        if prd_ver and art_ver and prd_ver != art_ver:
            return "INVALID", [f"版本不一致：status.md 成果版本为 {art_ver}，PRD.md 为 {prd_ver}"], details, 3
        if prd_ver and app_ver and prd_ver != app_ver:
            reasons.append(f"上游产物已变更导致旧审批失效：审批覆盖 {app_ver}，当前 PRD 为 {prd_ver}")

    # Operation 1: Returning to upstream stage (target < current)
    if op_type == "return_upstream":
        return "ALLOW", [f"允许退回上游阶段「{target_stage}」修订（注意：上游变更后须使受影响下游审批失效并重新评审）"], details, 0

    # Operation 2: Within-stage iteration (target == current)
    if op_type == "within_stage_iteration":
        if c_idx == 0:
            return "ALLOW", ["当前处于「需求分析中」，允许继续迭代需求与待决事项"], details, 0
        # For 设计中 and later: verify upstream approval is valid & no unresolved requirement items
        if not has_valid_upstream_approval(approval_record, gate_record, c_idx):
            reasons.append("缺少有效的上游阶段人工审批记录或上游审批已失效")
        if pending_field and not any(ok in pending_field for ok in ("无", "暂无", "已全部确认", "已关闭")) and pending_field != "0":
            reasons.append(f"status.md 存在未关闭待确认事项: {pending_field}")
        if unresolved_req:
            reasons.append(f"requirement.md 存在 {len(unresolved_req)} 项未关闭待确认事项")
        if reasons:
            return "BLOCK", reasons, details, 2
        return "ALLOW", [f"允许在「{current_stage}」阶段内继续迭代（上游审批有效，当前门禁：{gate_record or '未记录'}）"], details, 0

    # Operation 3: Illegal stage skip (target > current + 1)
    if op_type == "illegal_stage_skip":
        return "BLOCK", [f"禁止跨阶段跳级：当前为「{current_stage}」，不能直接进入「{target_stage}」"], details, 2

    # Operation 4: Advancing to next stage (target == current + 1)
    # Must pass CURRENT stage's exit gate (`门禁状态` / `最近门禁`) AND have no unresolved items
    if not gate_record:
        if not (approval_record and is_gate_passed(approval_record)):
            reasons.append("缺少当前阶段完成门禁状态或人工审批记录")
    elif not is_gate_passed(gate_record):
        reasons.append(f"当前阶段完成门禁未通过: {gate_record}")

    if pending_field and not any(ok in pending_field for ok in ("无", "暂无", "已全部确认", "已关闭")) and pending_field != "0":
        reasons.append(f"status.md 存在未关闭待确认事项: {pending_field}")
    if unresolved_req:
        reasons.append(f"requirement.md 存在 {len(unresolved_req)} 项未关闭待确认事项")

    if reasons:
        return "BLOCK", reasons, details, 2
    return "ALLOW", [f"当前阶段「{current_stage}」门禁已通过，允许进入下一阶段「{target_stage}」"], details, 0


def main():
    parser = argparse.ArgumentParser(description="Read-only stage gate admission check")
    parser.add_argument("--task-dir", required=True, help="Path to product workspace task directory")
    parser.add_argument("--target-stage", required=True, choices=STAGES, help="Target execution stage")
    args = parser.parse_args()
    decision, reasons, details, code = check_gate(args.task_dir, args.target_stage)
    emit(decision, reasons, details, code)


if __name__ == "__main__":
    main()
