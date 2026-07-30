#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
dream_processor.py - 梦境提炼

功能：
1. 每周日 03:00 执行梦境提炼
2. 读取本周记忆，跨域关联
3. 生成洞察和假设

用法：
    python dream_processor.py              # 执行梦境提炼
    python dream_processor.py --force      # 强制执行
"""

import os
import sys
import re
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
MEMORY_DIR = os.path.join(WINCLAW_HOME, "memory")
DREAMS_FILE = os.path.join(WINCLAW_HOME, "DREAMS.md")

def get_week_memories():
    """获取本周记忆"""
    if not os.path.exists(MEMORY_DIR):
        return []
    week_ago = datetime.now() - timedelta(days=7)
    files = []
    for f in os.listdir(MEMORY_DIR):
        if f.endswith(".md") and f != "compressed":
            path = os.path.join(MEMORY_DIR, f)
            mtime = datetime.fromtimestamp(os.path.getmtime(path))
            if mtime > week_ago:
                files.append(path)
    return files

def extract_themes(memories):
    """提取主题模式"""
    theme_counts = Counter()
    keywords = ["合同", "采购", "招标", "财务", "审核", "审批", "风险", "预算", "供应商", "付款",
                "优化", "配置", "部署", "监控", "告警", "备份", "恢复", "权限", "安全"]
    for path in memories:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        for kw in keywords:
            if kw in content:
                theme_counts[kw] += 1
    return theme_counts.most_common()

def generate_dreams(memories):
    """生成梦境记录"""
    themes = extract_themes(memories)

    entries = [f"## 梦境提炼 - {datetime.now().strftime('%Y-%m-%d')}", ""]

    if not themes:
        entries.append("本周无显著模式发现")
        return entries

    entries.append("### 跨域洞察")
    for theme, count in themes[:3]:
        if count >= 2:
            entries.append(f"- **{theme}**: 本周出现 {count} 次，可能存在跨域关联")

    entries.append("")
    entries.append("### 假设")
    for theme, count in themes[:2]:
        if count >= 3:
            entries.append(f"- {theme} 相关事务可能需要标准化流程")

    entries.append("")
    entries.append("### 建议行动")
    entries.append("- 考虑建立跨域知识关联索引")

    return entries

def main():
    import argparse
    parser = argparse.ArgumentParser(description="梦境提炼")
    parser.add_argument("--force", action="store_true", help="强制执行")
    args = parser.parse_args()

    memories = get_week_memories()
    print(f"[INFO] 找到 {len(memories)} 条本周记忆")

    if not memories and not args.force:
        print("[INFO] 无本周记忆，跳过梦境提炼")
        return

    entries = generate_dreams(memories)

    if os.path.exists(DREAMS_FILE):
        with open(DREAMS_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        today = datetime.now().strftime("%Y-%m-%d")
        if f"梦境提炼 - {today}" in content:
            print("[INFO] 今日梦境已存在，跳过")
            return
        new_content = content + "\n\n" + "\n".join(entries)
        with open(DREAMS_FILE, "w", encoding="utf-8") as f:
            f.write(new_content)
    else:
        header = ["# DREAMS.md", "", f"> 创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ""]
        full_content = "\n".join(header + entries)
        with open(DREAMS_FILE, "w", encoding="utf-8") as f:
            f.write(full_content)

    print("[OK] 梦境提炼完成")

if __name__ == "__main__":
    main()