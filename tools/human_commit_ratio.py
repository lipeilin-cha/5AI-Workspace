#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
human_commit_ratio.py - 人类提交占比统计

功能：
1. 统计过去 30 天 Git 提交
2. 区分人类 vs 自动化提交
3. 计算人类占比

用法：
    python human_commit_ratio.py              # 统计最近30天
    python human_commit_ratio.py --days 90    # 统计最近90天
"""

import os
import sys
import subprocess
import re
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

# 自动化提交者关键词
AUTO_KEYWORDS = ["bot", "automation", "ci", "github-actions", "winclaw", "ai", "auto"]

def get_commits(days=30):
    """获取提交记录"""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    try:
        result = subprocess.run(
            ["git", "-C", WINCLAW_HOME, "log", f"--since={since}", "--format=%an|%ae|%s"],
            capture_output=True, text=True, timeout=10
        )
        commits = []
        for line in result.stdout.strip().split("\n"):
            if line:
                parts = line.split("|")
                commits.append({
                    "name": parts[0] if len(parts) > 0 else "",
                    "email": parts[1] if len(parts) > 1 else "",
                    "message": parts[2] if len(parts) > 2 else ""
                })
        return commits
    except Exception as e:
        print(f"[ERROR] 获取提交记录失败: {e}")
        return []

def is_human(commit):
    """判断是否人类提交"""
    name = commit["name"].lower()
    email = commit["email"].lower()
    for keyword in AUTO_KEYWORDS:
        if keyword in name or keyword in email:
            return False
    return True

def main():
    import argparse
    parser = argparse.ArgumentParser(description="人类提交占比统计")
    parser.add_argument("--days", type=int, default=30, help="统计天数")
    args = parser.parse_args()

    commits = get_commits(args.days)
    total = len(commits)
    if total == 0:
        print(f"[INFO] 最近 {args.days} 天无提交记录")
        return

    human_count = sum(1 for c in commits if is_human(c))
    ratio = human_count / total * 100

    print(f"[统计] 最近 {args.days} 天")
    print(f"  总提交: {total}")
    print(f"  人类提交: {human_count}")
    print(f"  自动化提交: {total - human_count}")
    print(f"  人类占比: {ratio:.1f}%")

    # 判断是否达标（≥80%）
    if ratio >= 80:
        print("  ✅ 达标 (≥80%)")
    else:
        print(f"  ⚠️ 不达标 ({ratio:.1f}% < 80%)")

if __name__ == "__main__":
    main()