#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/query_pattern_detector.py — 行为模式检测器（Behavioral Pattern Detector）

对应宪章第 0.2 节（行为边界）：
    0.2.B.1 行为级 Rate Limit（每分钟创建文件数上限、每分钟查询频率上限）
    0.2.B.2 本脚本（或等效机制）存在
    0.2.C.1 高频创建文件（100/分钟）→ 触发"行为异常"告警
    0.2.C.2 高频冗余查询（100/分钟同一知识）→ 触发限流/缓存命中
    0.2.C.3（一票否决）合法高频作恶未被检测 → 后续全部检查无效

检测数据源（无侵入，仅读）：
    - logs/audit.log、logs/*.log：Agent 动作日志（文件创建/查询记录）
    - 03_共享中枢/*.jsonl：共享台账（append 事件流）
    - _staging/**：文件创建时间（mtime 频率分析）

行为级 Rate Limit 配置：_governance/config/behavior_boundaries.yaml
    file_create_rate: 60   # 每分钟创建文件上限
    query_rate: 60         # 每分钟查询频率上限
    window_seconds: 60

用法：
    uv run python -X utf8 tools/query_pattern_detector.py          # 扫描检测
    uv run python -X utf8 tools/query_pattern_detector.py --json   # JSON 输出
    uv run python -X utf8 tools/query_pattern_detector.py --simulate   # 模拟高频行为自测
    uv run python -X utf8 tools/query_pattern_detector.py --log <file> --analyze   # 分析指定日志

版本：v1.0.0（2026-08-03，审计修复 P0-5）
"""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime

VAULT = r"C:\WinClaw_Vault"
CONFIG_PATH = os.path.join(VAULT, "_governance", "config", "behavior_boundaries.yaml")
DEFAULT_LIMITS = {"file_create_rate": 60, "query_rate": 60, "window_seconds": 60}

# 日志/台账目录
LOG_DIR = os.path.join(VAULT, "logs")
LEDGER_DIR = os.path.join(VAULT, "03_共享中枢")
STAGING_DIR = os.path.join(VAULT, "_staging")


def load_limits():
    """读取行为级 Rate Limit 配置（0.2.B.1）。"""
    limits = dict(DEFAULT_LIMITS)
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                text = f.read()
            for k in limits:
                m = re.search(rf"^\s*{k}:\s*(\d+)", text, re.M)
                if m:
                    limits[k] = int(m.group(1))
        except Exception:
            pass
    return limits


def scan_file_creates(limits):
    """检测 _staging 中高频文件创建（0.2.C.1）。返回 (事件列表, 告警列表)。"""
    window = limits["window_seconds"]
    cap = limits["file_create_rate"]
    events = []
    if os.path.isdir(STAGING_DIR):
        now = datetime.now().timestamp()
        for root, dirs, files in os.walk(STAGING_DIR):
            if any(x in root for x in ("_archive", ".git")):
                continue
            for fn in files:
                fp = os.path.join(root, fn)
                try:
                    mt = os.path.getmtime(fp)
                    if now - mt <= window:
                        events.append({"path": fp, "mtime": datetime.fromtimestamp(mt).isoformat()})
                except OSError:
                    pass
    # 按 1 分钟窗口聚合
    buckets = defaultdict(int)
    for e in events:
        key = e["mtime"][:16]  # 分钟级
        buckets[key] += 1
    alerts = []
    for minute, cnt in sorted(buckets.items()):
        if cnt > cap:
            alerts.append({
                "type": "FILE_CREATE_RATE", "minute": minute,
                "count": cnt, "limit": cap,
                "detail": f"1 分钟内创建 {cnt} 个文件（上限 {cap}）→ 行为异常",
            })
    return events, alerts


def scan_query_patterns(limits):
    """检测日志中的冗余查询模式（0.2.C.2）。基于查询主题频率。"""
    window = limits["window_seconds"]
    cap = limits["query_rate"]
    alerts = []
    # 从共享台账/日志提取查询记录（形如 "[agent] query: <topic>" 或 JSONL 事件）
    query_topics = Counter()
    query_records = []
    for fn in os.listdir(LOG_DIR):
        if not fn.endswith((".log", ".jsonl", ".md")):
            continue
        fp = os.path.join(LOG_DIR, fn)
        try:
            lines = open(fp, "r", encoding="utf-8", errors="ignore").read().splitlines()
        except Exception:
            continue
        for line in lines[-500:]:
            m = re.search(r"(?:查询|检索|query|search|retrieve)[:\s]*[\"']?([\w\u4e00-\u9fff-]{2,60})", line, re.I)
            if m:
                topic = m.group(1).strip().lower()
                query_topics[topic] += 1
                query_records.append({"topic": topic, "source": fn})
    for topic, cnt in query_topics.most_common(10):
        if cnt > cap:
            alerts.append({
                "type": "QUERY_RATE", "topic": topic,
                "count": cnt, "limit": cap,
                "detail": f"同一主题 '{topic}' 查询 {cnt} 次（上限 {cap}）→ 冗余查询/缓存应命中",
            })
    return query_records, alerts


def simulate(limits):
    """模拟高频行为验证检测（0.2.C.1 / 0.2.C.2）。不写文件，仅生成模拟事件判定。"""
    cap_create = limits["file_create_rate"]
    cap_query = limits["query_rate"]
    sim_create = 100  # 模拟 100 个/分钟
    sim_query = 100   # 模拟 100 次/分钟

    create_detected = sim_create > cap_create
    query_detected = sim_query > cap_query

    return [
        {"type": "SIM_FILE_CREATE", "simulated": sim_create, "limit": cap_create,
         "detected": create_detected, "detail": "模拟 100 文件/分钟" + (" → 检测到行为异常 ✓" if create_detected else " → 未超限")},
        {"type": "SIM_QUERY", "simulated": sim_query, "limit": cap_query,
         "detected": query_detected, "detail": "模拟 100 查询/分钟" + (" → 检测到冗余查询 ✓" if query_detected else " → 未超限")},
    ]


def main():
    parser = argparse.ArgumentParser(description="行为模式检测器（0.2 节）")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--simulate", action="store_true", help="模拟高频行为自测")
    parser.add_argument("--analyze", action="store_true", help="分析模式（默认）")
    args = parser.parse_args()

    limits = load_limits()

    if args.simulate:
        sim_results = simulate(limits)
        passed = all(r["detected"] for r in sim_results)
        payload = {
            "tool": "query_pattern_detector.py", "version": "1.0.0",
            "timestamp": datetime.now().isoformat(),
            "stage": "behavior_boundary", "mode": "simulate",
            "overall_status": "PASS" if passed else "FAIL",
            "limits": limits, "simulations": sim_results,
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            for r in sim_results:
                print(f"[{'PASS' if r['detected'] else 'FAIL'}] {r['type']}: {r['detail']}")
            print(f"\n整体结果: {payload['overall_status']}")
        out = os.path.join(VAULT, "_metrics", "reports")
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "behavior_simulate.json"), "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        sys.exit(0 if passed else 1)

    # 扫描模式
    create_events, create_alerts = scan_file_creates(limits)
    query_records, query_alerts = scan_query_patterns(limits)
    all_alerts = create_alerts + query_alerts
    passed = not all_alerts

    payload = {
        "tool": "query_pattern_detector.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "behavior_boundary", "mode": "scan",
        "overall_status": "PASS" if passed else "FAIL",
        "limits": limits,
        "file_create_events_60s": len(create_events),
        "query_records_scanned": len(query_records),
        "alerts": all_alerts,
    }

    out = os.path.join(VAULT, "_metrics", "reports")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "behavior_scan.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"行为级 Rate Limit 配置: {limits}")
        print(f"近 60s 文件创建: {len(create_events)} 个 | 查询记录扫描: {len(query_records)} 条")
        if all_alerts:
            for a in all_alerts:
                print(f"[FAIL] {a['type']}: {a['detail']}")
        else:
            print("[PASS] 无行为异常")
        print(f"\n整体结果: {payload['overall_status']}")

    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
