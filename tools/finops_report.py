#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
finops_report.py - 成本报表生成

功能：
1. 统计各模型 Token 消耗
2. 生成月度成本报告
3. 输出 Markdown 格式

用法：
    python finops_report.py                    # 生成月度报告
    python finops_report.py --monthly          # 生成月度报告
    python finops_report.py --daily            # 生成日报
"""

import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOGS_DIR = os.path.join(WINCLAW_HOME, "logs")
REPORTS_DIR = os.path.join(WINCLAW_HOME, "reports")

def parse_logs():
    """解析日志提取 Token 消耗"""
    stats = defaultdict(int)
    log_pattern = re.compile(r'tokens[=:]\s*(\d+)', re.IGNORECASE)

    if not os.path.exists(LOGS_DIR):
        return stats

    for f in os.listdir(LOGS_DIR):
        if f.endswith(".log"):
            path = os.path.join(LOGS_DIR, f)
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as file:
                    for line in file:
                        if "token" in line.lower():
                            match = log_pattern.search(line)
                            if match:
                                stats[f] += int(match.group(1))
            except:
                pass

    return stats

def main():
    import argparse
    parser = argparse.ArgumentParser(description="成本报表生成")
    parser.add_argument("--daily", action="store_true", help="生成日报")
    parser.add_argument("--monthly", action="store_true", help="生成月报")
    args = parser.parse_args()

    os.makedirs(REPORTS_DIR, exist_ok=True)

    stats = parse_logs()
    total_tokens = sum(stats.values())

    date_str = datetime.now().strftime("%Y%m%d")
    report_path = os.path.join(REPORTS_DIR, f"cost_report_{date_str}.md")

    lines = [
        f"# 成本报告 - {datetime.now().strftime('%Y-%m-%d')}",
        "",
        "## 摘要",
        f"- 总 Token 消耗: {total_tokens:,}",
        f"- 来源日志文件: {len(stats)} 个",
        "",
        "## 按日志文件",
        "",
        "| 日志文件 | Token 消耗 | 占比 |",
        "|:---|:---:|:---:|"
    ]

    for f, count in sorted(stats.items(), key=lambda x: -x[1]):
        pct = count / total_tokens * 100 if total_tokens > 0 else 0
        lines.append(f"| {f} | {count:,} | {pct:.1f}% |")

    lines.extend([
        "",
        "## 费用估算",
        "",
        "| 模型 | 消耗 | 单价 | 费用 |",
        "|:---|:---:|:---:|:---:|",
        "| 智谱AI (免费) | 0 | ¥0 | ¥0 |",
        "| 硅基流动 (免费) | 0 | ¥0 | ¥0 |",
        "| NVIDIA NIM (免费) | 0 | ¥0 | ¥0 |",
        "| DeepSeek | 0 | ¥0.001/1K | ¥0 |",
        "",
        f"---",
        f"*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
    ])

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"[OK] 报告已生成: {report_path}")

if __name__ == "__main__":
    main()