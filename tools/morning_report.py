#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Morning Report (D4 早报占位)
读取昨日 heartbeat.log 与最新 knowledge_health_*.json，输出 Markdown 摘要。
用法：
    python tools/morning_report.py            # 最近 24h 数据窗口
    python tools/morning_report.py --yesterday  # 同上（兼容验收口径）
暂不自动发送，仅输出 Markdown 字符串。
"""
import os, sys, json, glob, re, argparse
from datetime import datetime
from collections import Counter

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOGS = os.path.join(VAULT, "logs")
HEARTBEAT = os.path.join(LOGS, "heartbeat.log")
WINDOW_LINES = 900   # 5min/次探针 x 3 行 ≈ 24h（含余量）

def parse_heartbeat(lines):
    cnt = Counter()
    for line in lines:
        m = re.search(r"STATUS=(\w+)", line)
        if m:
            cnt[m.group(1)] += 1
    return cnt

def latest_khc_report():
    """取最新的 knowledge_health_YYYYMMDD.json（排除旧版 knowledge_health.json）"""
    cands = sorted(glob.glob(os.path.join(LOGS, "knowledge_health_*.json")))
    if not cands:
        return None
    return cands[-1]

def build_report():
    now = datetime.now()
    lines = []
    # 1) 心跳健康
    total = ok = 0
    cnt = Counter()
    if os.path.exists(HEARTBEAT):
        with open(HEARTBEAT, encoding="utf-8", errors="replace") as f:
            tail = f.readlines()[-WINDOW_LINES:]
        cnt = parse_heartbeat(tail)
        total = sum(cnt.values())
        ok = cnt.get("OK", 0)
    health_pct = (ok / total * 100) if total else 0.0
    # 2) 知识库合规
    khc_path = latest_khc_report()
    khc = {}
    if khc_path:
        try:
            with open(khc_path, encoding="utf-8") as f:
                khc = json.load(f)
        except Exception:
            khc = {}
    total_files = khc.get("total_files", khc.get("stats", {}).get("total_files", "N/A"))
    valid_fm = khc.get("valid_frontmatter", khc.get("stats", {}).get("valid_frontmatter", "N/A"))
    broken = len(khc.get("errors", {}).get("broken_links", [])) if isinstance(khc.get("errors"), dict) else "N/A"
    fm_pct = (valid_fm / total_files * 100) if isinstance(total_files, int) and isinstance(valid_fm, int) and total_files else "N/A"

    out = []
    out.append(f"# WinClaw 早报（{now.strftime('%Y-%m-%d')}）")
    out.append("")
    out.append("## 系统健康（最近 24h 窗口）")
    out.append("")
    out.append(f"- **健康时长占比**：{health_pct:.1f}%（OK {ok}/{total} 条探针行）")
    out.append(f"- **FAIL 行数**：{cnt.get('FAIL', 0)}")
    out.append(f"- **L1_TRIGGER**：{cnt.get('L1_TRIGGER', 0)} | **AUTO_FIX**：{cnt.get('AUTO_FIX', 0)} | **ALERT**：{cnt.get('ALERT', 0)} | **WARN**：{cnt.get('WARN', 0)}")
    out.append("")
    out.append("## 知识库合规（最新 khc 报告）")
    out.append("")
    out.append(f"- 数据源：`{os.path.basename(khc_path) if khc_path else 'N/A'}`")
    out.append(f"- **FM 合规率**：{fm_pct if isinstance(fm_pct, str) else f'{fm_pct:.1f}%'}（{valid_fm}/{total_files}）")
    out.append(f"- **断链数**：{broken}")
    out.append("")
    out.append("---")
    out.append(f"*由 tools/morning_report.py 生成 · {now.isoformat()}*")
    return "\n".join(out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="WinClaw 早报（D4 占位）")
    ap.add_argument("--yesterday", action="store_true", help="统计最近 24h 数据窗口")
    args = ap.parse_args()
    print(build_report())
