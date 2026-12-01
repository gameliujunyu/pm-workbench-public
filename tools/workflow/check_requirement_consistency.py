#!/usr/bin/env python3
"""Read-only requirement incremental consistency & concurrency validator (AG-05.5.5).

Scope Note: Validates structural schema, BR-xxx uniqueness, status transitions,
confirmed-rule preservation, pending count, version sync, PRD/AC references,
and SHA-256 concurrency digests. Does NOT validate natural-language semantic equivalence.

Exit codes:
  0 = PASS
  2 = FAIL (consistency or rule-protection violation)
  3 = INVALID (missing files or malformed metadata)
  4 = CONFLICT (concurrent modification detected via SHA-256)
  5 = LEGACY_SCHEMA (missing structured BR-xxx table; never silently passes)
"""

import argparse
import hashlib
import json
import os
import re
import sys

VALID_STATUSES = {"待确认", "已确认", "待变更确认", "已废弃"}
BR_ID_RE = re.compile(r"^BR-\d{3,}$")
AC_ID_RE = re.compile(r"\bAC-\d{2,}\b")
VER_RE = re.compile(r"(?:版本\*{0,2}[：:\s]+|PRD\s+)(v\d+\.\d+(?:\.\d+)?)", re.I)
NUM_RE = re.compile(r"(\d+)\s*项")


def sha256_file(path: str):
    if not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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


def parse_br_table(req_text: str):
    """Parse structured BR-xxx Markdown table from requirement.md."""
    lines = req_text.splitlines()
    rows = []
    in_table = False
    headers = []
    for line in lines:
        s = line.strip()
        if s.startswith("|") and "规则编号" in s and "确认状态" in s:
            headers = [c.strip() for c in s.strip("|").split("|")]
            in_table = True
            continue
        if in_table:
            if not s.startswith("|"):
                break
            if re.match(r"^\|[\s:-]+\|", s):
                continue
            cols = [c.strip() for c in s.strip("|").split("|")]
            if len(cols) < 8:
                cols.extend([""] * (8 - len(cols)))
            rows.append({
                "id": cols[0],
                "name": cols[1],
                "content": cols[2],
                "status": cols[3],
                "basis": cols[4],
                "version": cols[5],
                "prd_ref": cols[6],
                "ac_ref": cols[7],
            })
    return bool(headers), rows


def build_snapshot(task_dir: str) -> dict:
    files = {
        name: sha256_file(os.path.join(task_dir, name))
        for name in ("requirement.md", "PRD.md", "status.md")
    }
    req_path = os.path.join(task_dir, "requirement.md")
    rules = {}
    if os.path.isfile(req_path):
        with open(req_path, "r", encoding="utf-8") as f:
            has_table, rows = parse_br_table(f.read())
        if has_table:
            for r in rows:
                rules[r["id"]] = r
    return {"files": files, "rules": rules}


def extract_version(text: str):
    m = VER_RE.search(text)
    return m.group(1).lower() if m else None


def check_consistency(task_dir: str, baseline_path=None, hashes_path=None, allow_delete=None):
    allow_delete_set = set(allow_delete or [])
    req_path = os.path.join(task_dir, "requirement.md")
    prd_path = os.path.join(task_dir, "PRD.md")
    status_path = os.path.join(task_dir, "status.md")

    for p, name in ((req_path, "requirement.md"), (prd_path, "PRD.md"), (status_path, "status.md")):
        if not os.path.isfile(p):
            return "INVALID", [f"缺少必要文件: {name}"], {}, 3

    # 1. Concurrency check (SHA-256)
    if hashes_path:
        with open(hashes_path, "r", encoding="utf-8") as f:
            expected = json.load(f)
        expected_files = expected.get("files", expected)
        for fname, exp_hash in expected_files.items():
            cur_hash = sha256_file(os.path.join(task_dir, fname))
            if exp_hash and cur_hash != exp_hash:
                return (
                    "CONFLICT",
                    [f"检测到并发修改：{fname} 摘要已变化，停止覆盖，请重新读取最新文件"],
                    {"file": fname, "expected": exp_hash, "actual": cur_hash},
                    4,
                )

    with open(req_path, "r", encoding="utf-8") as f:
        req_text = f.read()
    with open(prd_path, "r", encoding="utf-8") as f:
        prd_text = f.read()
    with open(status_path, "r", encoding="utf-8") as f:
        status_text = f.read()

    # 2. Legacy schema check
    has_table, rows = parse_br_table(req_text)
    if not has_table:
        return (
            "LEGACY_SCHEMA",
            ["requirement.md 缺少结构化业务规则清单（BR-xxx 表格），旧格式不静默放行，请先按契约补全规则编号"],
            {},
            5,
        )

    errors = []
    seen_ids = set()
    cur_rules = {}
    pending_count = 0
    confirmed_count = 0
    req_ac_ids = set(AC_ID_RE.findall(req_text))

    # 3. BR uniqueness, status validity, PRD & AC references
    for r in rows:
        rid = r["id"]
        if not BR_ID_RE.match(rid):
            errors.append(f"非法规则编号格式: '{rid}'（应为 BR-001 起）")
        if rid in seen_ids:
            errors.append(f"规则编号重复: {rid}")
        seen_ids.add(rid)
        cur_rules[rid] = r

        if r["status"] not in VALID_STATUSES:
            errors.append(f"{rid} 确认状态非法: '{r['status']}'")
        if not r["content"]:
            errors.append(f"{rid} 规则内容为空")

        if r["status"] in ("待确认", "待变更确认"):
            pending_count += 1
        elif r["status"] == "已确认":
            confirmed_count += 1
            if not r["basis"] or r["basis"] in ("待确认", "暂无", "-"):
                errors.append(f"{rid} 为已确认状态但缺少确认依据")
            if not r["prd_ref"]:
                errors.append(f"{rid} 为已确认状态但缺少关联 PRD 条款")
            if not r["ac_ref"]:
                errors.append(f"{rid} 为已确认状态但缺少关联验收标准")
            if rid not in prd_text:
                errors.append(f"PRD.md 未引用已确认规则 {rid}")
            for ac in AC_ID_RE.findall(r["ac_ref"]):
                if ac not in req_ac_ids:
                    errors.append(f"{rid} 引用的 {ac} 在 requirement.md 中不存在")

    # 4. Baseline protection (accidental loss / unauthorized delete / downgrade / silent content tampering)
    if baseline_path:
        with open(baseline_path, "r", encoding="utf-8") as f:
            base_data = json.load(f)
        base_rules = base_data.get("rules", {})
        for bid, br in base_rules.items():
            if br.get("status") == "已确认":
                if bid not in cur_rules:
                    if bid not in allow_delete_set:
                        errors.append(f"已确认规则 {bid} 丢失（未经授权删除）")
                    continue
                cr = cur_rules[bid]
                if cr["status"] == "待确认":
                    errors.append(f"已确认规则 {bid} 不得自动回退为「待确认」")
                if cr["content"] != br.get("content") and cr["status"] == "已确认":
                    # Content changed while still marked 已确认 -> must have version/basis update or 待变更确认
                    if cr["version"] == br.get("version") and cr["basis"] == br.get("basis"):
                        errors.append(f"已确认规则 {bid} 内容被修改但未标记「待变更确认」或未更新变更版本与依据")

    # 5. Pending count consistency with status.md
    status_fields = parse_kv_fields(status_text)
    pending_field = status_fields.get("待确认事项", "")
    if pending_count == 0:
        if pending_field and not any(ok in pending_field for ok in ("无", "暂无", "已全部确认", "已关闭")) and pending_field != "0":
            errors.append(f"规则清单待决数为 0，但 status.md 待确认事项仍为: {pending_field}")
    else:
        if not pending_field or any(ok in pending_field for ok in ("无", "已全部确认", "已关闭")) or pending_field == "0":
            errors.append(f"规则清单存在 {pending_count} 项待决，但 status.md 未如实记录")
        else:
            m_num = NUM_RE.search(pending_field)
            if m_num and int(m_num.group(1)) != pending_count:
                errors.append(f"待决数量不一致：规则清单为 {pending_count} 项，status.md 记录为 {m_num.group(1)} 项")

    # 6. Version consistency across requirement.md, PRD.md, status.md
    req_ver = extract_version(req_text[:1000])
    prd_ver = extract_version(prd_text[:1000])
    status_ver = extract_version(status_fields.get("成果版本", "")) or extract_version(status_text[:1000])
    vers = {k: v for k, v in (("requirement.md", req_ver), ("PRD.md", prd_ver), ("status.md", status_ver)) if v}
    if len(set(vers.values())) > 1:
        errors.append(f"三文件版本不一致: {vers}")

    details = {
        "task_dir": task_dir,
        "total_rules": len(rows),
        "confirmed_count": confirmed_count,
        "pending_count": pending_count,
        "versions": vers,
        "scope_note": "仅校验结构、编号、版本、引用与摘要一致性；不替代业务语义人工评审。",
    }

    if errors:
        return "FAIL", errors, details, 2
    return "PASS", ["结构化规则、版本、引用与待决数量一致性校验通过"], details, 0


def main():
    parser = argparse.ArgumentParser(description="Requirement incremental consistency & concurrency validator")
    parser.add_argument("--task-dir", required=True, help="Task directory path")
    parser.add_argument("--snapshot", action="store_true", help="Output SHA-256 & baseline rules JSON snapshot")
    parser.add_argument("--baseline-json", help="Path to pre-edit snapshot JSON for rule protection")
    parser.add_argument("--expected-hashes", help="Path to pre-edit snapshot JSON for concurrency check")
    parser.add_argument("--allow-delete", help="Comma-separated BR IDs explicitly authorized for deletion")
    args = parser.parse_args()

    if args.snapshot:
        print(json.dumps(build_snapshot(args.task_dir), ensure_ascii=False, indent=2))
        sys.exit(0)

    allow_del = [x.strip() for x in args.allow_delete.split(",")] if args.allow_delete else []
    status, reasons, details, code = check_consistency(
        args.task_dir, args.baseline_json, args.expected_hashes, allow_del
    )
    print(json.dumps({"status": status, "reasons": reasons, "details": details}, ensure_ascii=False, indent=2))
    sys.exit(code)


if __name__ == "__main__":
    main()
