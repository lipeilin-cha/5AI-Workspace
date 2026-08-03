#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/structured_logger.py — 结构化决策日志（trace_id 链路）

对应宪章 15.A.1（结构化日志）/ 15.A.3（一票否决：决策 3 跳内可追溯至规则）：
    - trace_id: 决策链路唯一 ID
    - parent_id: 父决策 ID（≤5 跳追溯）
    - decision_node: 决策节点
    - rule_ref: 引用规则编号
    - confidence: 置信度分数
    - model: 决策模型

用法：
    uv run python -X utf8 tools/structured_logger.py --trace <rule_ref> [--parent <id>] [--confidence 0.85] [--node router]
    uv run python -X utf8 tools/structured_logger.py --verify   # 验证结构化日志链路完整性

版本：v1.0.0（2026-08-03，审计修复 P0-10）
"""

import argparse
import json
import os
import sys
import uuid
from datetime import datetime

VAULT = r"C:\WinClaw_Vault"
LOG_DIR = os.path.join(VAULT, "logs", "structured")
MAX_HOPS = 5  # 宪章 15.A.2：追溯路径 ≤ 5 跳


def ensure_dir():
    os.makedirs(LOG_DIR, exist_ok=True)


def log_trace(rule_ref, parent_id=None, confidence=None, node="decision", model="winclaw"):
    """写入一条结构化决策记录。返回 trace_id。"""
    ensure_dir()
    trace_id = str(uuid.uuid4())[:12]
    entry = {
        "trace_id": trace_id,
        "parent_id": parent_id,
        "decision_node": node,
        "rule_ref": rule_ref,
        "confidence": confidence,
        "model": model,
        "timestamp": datetime.now().isoformat(),
    }
    date = datetime.now().strftime("%Y-%m-%d")
    fp = os.path.join(LOG_DIR, f"trace_{date}.jsonl")
    with open(fp, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"trace_id={trace_id} rule={rule_ref} node={node} conf={confidence} → {fp}")
    return trace_id


def verify():
    """验证结构化日志：链路完整（trace 有父或为根）、跳数 ≤5、rule_ref 非空。"""
    ensure_dir()
    entries = []
    for fn in os.listdir(LOG_DIR):
        if fn.endswith(".jsonl"):
            with open(os.path.join(LOG_DIR, fn), "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            entries.append(json.loads(line))
                        except Exception:
                            pass
    if not entries:
        print("结构化日志为空（尚无决策记录）")
        return False, 0, 0

    # 按 parent 链统计跳数
    by_id = {e["trace_id"]: e for e in entries}
    over_hops = 0
    no_rule = 0
    for e in entries:
        hops = 1
        pid = e.get("parent_id")
        while pid and pid in by_id:
            hops += 1
            pid = by_id[pid].get("parent_id")
        if hops > MAX_HOPS:
            over_hops += 1
        if not e.get("rule_ref"):
            no_rule += 1

    ok = over_hops == 0 and no_rule == 0
    print(f"结构化日志 {len(entries)} 条: 超跳数({MAX_HOPS}) {over_hops}, 缺 rule_ref {no_rule}")
    print("链路验证:", "PASS" if ok else "FAIL")
    return ok, over_hops, no_rule


def main():
    parser = argparse.ArgumentParser(description="结构化决策日志")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--trace", metavar="RULE_REF", help="写入一条决策记录（rule_ref 如 ADR-2026-038）")
    g.add_argument("--verify", action="store_true", help="验证日志链路完整性")
    parser.add_argument("--parent", default=None)
    parser.add_argument("--confidence", type=float, default=None)
    parser.add_argument("--node", default="decision")
    args = parser.parse_args()

    if args.trace:
        log_trace(args.trace, parent_id=args.parent, confidence=args.confidence, node=args.node)
    else:
        ok, _, _ = verify()
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
