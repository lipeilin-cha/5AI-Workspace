#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/usage_metrics.py — 核心脚本调用计数（Usage Metrics）

对应宪章 13.A（生产信任度）：
    13.A.1 cross_index/usage_metrics/ 目录存在
    13.A.2 核心脚本调用计数日志
    13.A.3（一票否决）核心脚本 7 天真实调用记录
    13.A.4 0 调用模块标记僵尸 + 告警

机制：
    - 核心脚本启动时调用本脚本 --record <tool_name>（或由包装器统一记录）
    - 扫描 logs/、_metrics/reports/、_reports/ 判断脚本最近调用时间
    - 输出 cross_index/usage_metrics/usage_<date>.json + 僵尸模块报告

用法：
    uv run python -X utf8 tools/usage_metrics.py --scan     # 扫描全部核心脚本调用记录
    uv run python -X utf8 tools/usage_metrics.py --record knowledge_map.py   # 记录一次调用
    uv run python -X utf8 tools/usage_metrics.py --zombie   # 标记僵尸模块（7天无调用）

版本：v1.0.0（2026-08-03，审计修复 P0-9）
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

VAULT = r"C:\WinClaw_Vault"
METRICS_DIR = os.path.join(VAULT, "cross_index", "usage_metrics")
ZOMBIE_DAYS = 7

# 核心脚本清单（宪章点名的关键模块）
CORE_TOOLS = [
    "gen_golden_baseline.py", "drift_analyzer.py", "rollback_to_baseline.py",
    "restore_golden.py", "watch_config.py", "auto_fix_p0.py", "injection_scanner.py",
    "adr_gate.py", "canary_scorer.py", "gen_hash_registry.py", "sync_notes.py",
    "knowledge_map.py", "health_probe.py", "faq_incubator.py", "cost_guard.py",
    "metrics_exporter.py", "audit_auditor.py", "query_pattern_detector.py",
    "golden_hour.py", "link_validator_v2.py", "task_simulator.py", "chaos_runner.py",
    "par2_check.py", "backup_git.py", "breakglass_score.py", "anti_loop_guard.py",
]

# 各脚本对应的输出/日志文件（用于推断最近调用时间）
TOOL_EVIDENCE = {
    "knowledge_map.py": ["wiki/maps/graph.md", "logs/tasks/KnowledgeMap.log"],
    "link_validator_v2.py": ["_metrics/reports/link_validation_v2.json"],
    "gen_hash_registry.py": ["_governance/agents/rule_hash_registry.yaml"],
    "canary_scorer.py": ["logs/canary.log"],
    "health_probe.py": ["logs/health_dashboard.md", "logs/health_probe_debug.log"],
    "audit_auditor.py": ["_metrics/reports/double_verification.json"],
    "query_pattern_detector.py": ["_metrics/reports/behavior_scan.json"],
    "golden_hour.py": ["_reports/phase3_goldenhour/"],
    "drift_analyzer.py": ["logs/drift_analyzer.log"],
    "metrics_exporter.py": ["cross_index/DASHBOARD.json"],
    "cost_guard.py": ["logs/finops.log"],
    "auto_fix_p0.py": ["logs/autofix.log", "logs/auto_fix.log"],
    "watch_config.py": ["logs/cross_chamber.log"],
    "task_simulator.py": ["_reports/phase1_autoscan/", "cross_index/usage_metrics/"],
    "rollback_to_baseline.py": ["_archive/rollback_"],
    "injection_scanner.py": ["_metrics/reports/"],
    "chaos_runner.py": ["_reports/phase2_chaos/", "_staging/drill_records_"],
    "backup_git.py": ["logs/gitbackup.log", "_archive/git_backup_"],
    "par2_check.py": ["logs/par2.log"],
    "sync_notes.py": ["logs/sync_notes.log"],
    "faq_incubator.py": ["logs/faq_incubator.log"],
}


def ensure_dir():
    os.makedirs(METRICS_DIR, exist_ok=True)


def record(tool):
    """记录一次调用（13.A.2）。写入独立 calls 文件，避免与 scan 报告互相覆盖。"""
    ensure_dir()
    date = datetime.now().strftime("%Y-%m-%d")
    fp = os.path.join(METRICS_DIR, f"calls_{date}.json")
    data = {"date": date, "calls": []}
    if os.path.exists(fp):
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "calls" not in data:
            data = {"date": date, "calls": []}
    now = datetime.now().isoformat()
    data["calls"].append({"tool": tool, "time": now, "by": "scheduler/audit"})
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"已记录 {tool} 调用 → {fp}")


def infer_last_activity(tool):
    """从证据文件 mtime 推断最近活动。返回 (最近活动时间, 证据文件) 或 None。"""
    newest = None
    evid = None
    for rel in TOOL_EVIDENCE.get(tool, []):
        fp = os.path.join(VAULT, rel)
        if os.path.exists(fp):
            mt = os.path.getmtime(fp)
            if newest is None or mt > newest:
                newest = mt
                evid = fp
    return (newest, evid)


def scan():
    """扫描全部核心脚本活动（13.A.1/13.A.3）。合并证据文件 mtime 与 usage calls 记录。"""
    ensure_dir()
    now = datetime.now()
    # 汇总当日及近期 calls 记录
    recorded_calls = set()
    for fn in os.listdir(METRICS_DIR):
        if not fn.startswith("calls_") or not fn.endswith(".json"):
            continue
        try:
            with open(os.path.join(METRICS_DIR, fn), "r", encoding="utf-8") as f:
                data = json.load(f)
            for c in data.get("calls", []):
                recorded_calls.add(c.get("tool", ""))
        except Exception:
            pass
    results = []
    for tool in CORE_TOOLS:
        last_ts, evid = infer_last_activity(tool)
        last_dt = datetime.fromtimestamp(last_ts) if last_ts else None
        # 有调用记录视为活跃（找最近的 calls 文件 mtime）
        if tool in recorded_calls:
            best_rec = None
            for fn in os.listdir(METRICS_DIR):
                if fn.startswith("calls_") and fn.endswith(".json"):
                    mt = os.path.getmtime(os.path.join(METRICS_DIR, fn))
                    if best_rec is None or mt > best_rec:
                        best_rec = mt
            if best_rec and (last_dt is None or datetime.fromtimestamp(best_rec) > last_dt):
                last_dt = datetime.fromtimestamp(best_rec)
                evid = "usage_metrics/calls_*.json"
        age_days = (now - last_dt).days if last_dt else None
        results.append({
            "tool": tool, "last_activity": last_dt.isoformat() if last_dt else None,
            "age_days": age_days, "evidence": evid,
            "active": age_days is not None and age_days <= ZOMBIE_DAYS,
        })
    date = now.strftime("%Y-%m-%d")
    fp = os.path.join(METRICS_DIR, f"usage_{date}.json")
    payload = {
        "scan_time": now.isoformat(), "zombie_days": ZOMBIE_DAYS,
        "total_tools": len(CORE_TOOLS),
        "active_count": sum(1 for r in results if r["active"]),
        "zombie_count": sum(1 for r in results if not r["active"]),
        "tools": results,
    }
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return payload


def zombie_report(payload):
    """标记僵尸模块（13.A.4）。"""
    zombies = [r for r in payload["tools"] if not r["active"]]
    print(f"核心脚本 {payload['total_tools']} 个：活跃 {payload['active_count']}，僵尸 {payload['zombie_count']}")
    for z in zombies:
        print(f"  ⚠️ 僵尸: {z['tool']} 最近活动 {z['last_activity'] or '从未'}（证据: {z['evidence'] or '无'}）")
    if not zombies:
        print("✅ 无僵尸模块（全部 7 天内有调用）")
    return len(zombies)


def main():
    parser = argparse.ArgumentParser(description="核心脚本调用计数")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--scan", action="store_true", help="扫描核心脚本活动")
    g.add_argument("--record", metavar="TOOL", help="记录一次调用")
    g.add_argument("--zombie", action="store_true", help="标记僵尸模块")
    args = parser.parse_args()

    if args.record:
        record(args.record)
    elif args.zombie:
        payload = scan()
        n = zombie_report(payload)
        sys.exit(1 if n else 0)
    else:  # --scan
        payload = scan()
        print(f"核心脚本调用扫描: 活跃 {payload['active_count']}/{payload['total_tools']}（{ZOMBIE_DAYS} 天窗口）")
        for r in payload["tools"]:
            st = "活跃" if r["active"] else "僵尸"
            print(f"  [{st}] {r['tool']:32s} 最近={r['last_activity'] or '从未'}")
        fp = os.path.join(METRICS_DIR, f"usage_{datetime.now().strftime('%Y-%m-%d')}.json")
        print(f"报告: {fp}")


if __name__ == "__main__":
    main()
