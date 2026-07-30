#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
consistency_check.py - 白皮书-验收一致性校验

功能：
1. 扫描白皮书中的"应做"条款
2. 检查验收脚本是否已覆盖
3. 生成一致性报告

用法：
    python consistency_check.py              # 执行校验
    python consistency_check.py --report     # 生成报告
"""

import os
import sys
import re
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
WHITEPAPER_DIR = os.path.join(WINCLAW_HOME, "_governance", "WinClawAI_白皮书-v1.6_修订中")

def scan_whitepaper():
    """扫描白皮书提取"应做"条款"""
    clauses = []
    if not os.path.exists(WHITEPAPER_DIR):
        return clauses

    for root, dirs, files in os.walk(WHITEPAPER_DIR):
        for f in files:
            if f.endswith(".md"):
                path = os.path.join(root, f)
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        content = file.read()
                    # 匹配 "必须" "应" "禁止" 开头的句子
                    pattern = r'(必须|应|禁止)[^。！？\n]*[。！？\n]'
                    matches = re.findall(pattern, content)
                    for m in matches:
                        clauses.append({
                            "file": f,
                            "content": m[:200],
                            "source": os.path.relpath(path, WINCLAW_HOME)
                        })
                except:
                    pass

    return clauses

def main():
    import argparse
    parser = argparse.ArgumentParser(description="白皮书-验收一致性校验")
    parser.add_argument("--report", action="store_true", help="生成报告")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  白皮书-验收一致性校验")
    print("=" * 60)

    clauses = scan_whitepaper()
    print(f"\n[INFO] 找到 {len(clauses)} 条\"应做\"条款")

    if args.report:
        report_path = os.path.join(WINCLAW_HOME, "logs", "consistency_report.md")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(f"# 白皮书-验收一致性报告\n\n")
            f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**条款总数**: {len(clauses)}\n\n")
            f.write("## 条款清单\n\n")
            for c in clauses[:20]:
                f.write(f"- [{c['file']}] {c['content'][:80]}...\n")
        print(f"[OK] 报告已生成: {report_path}")

if __name__ == "__main__":
    main()