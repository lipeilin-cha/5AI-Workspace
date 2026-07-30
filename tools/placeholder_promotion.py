#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
placeholder_promotion.py - 占位文件转正

功能：
1. 扫描 type:placeholder 的文件
2. 检查是否可转正（内容已填充）
3. 自动升级 Frontmatter

用法：
    python placeholder_promotion.py                  # 扫描并列出可转正
    python placeholder_promotion.py --promote <id>   # 转正指定文件
    python placeholder_promotion.py --auto           # 自动转正
"""

import os
import sys
import re
import json
from pathlib import Path
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED_DIR = os.path.join(WINCLAW_HOME, "_approved")
STAGING_DIR = os.path.join(WINCLAW_HOME, "_staging")
GOVERNANCE_DIR = os.path.join(WINCLAW_HOME, "_governance")
ADR_DIR = os.path.join(GOVERNANCE_DIR, "ADR")

def scan_placeholders():
    """扫描占位文件"""
    placeholders = []
    for root, dirs, files in os.walk(APPROVED_DIR):
        for f in files:
            if f.endswith(".md"):
                path = os.path.join(root, f)
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        content = file.read()
                    if "type: placeholder" in content:
                        placeholders.append({
                            "path": path,
                            "rel_path": os.path.relpath(path, WINCLAW_HOME),
                            "content": content,
                            "size": os.path.getsize(path)
                        })
                except:
                    pass
    return placeholders

def is_ready_for_promotion(placeholder):
    """检查是否可转正"""
    content = placeholder["content"]

    # 检查内容是否充实
    content_body = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL)
    words = len(re.findall(r'\w+', content_body))

    # 至少 50 个词才算有内容
    if words < 50:
        return False, f"内容过少 ({words} 词)"

    # 检查是否包含占位说明
    if "待完善" in content or "TODO" in content or "待补充" in content:
        return False, "包含占位标记"

    return True, "可转正"

def promote_placeholder(placeholder, domain=None):
    """转正占位文件"""
    path = placeholder["path"]
    content = placeholder["content"]

    # 修改 Frontmatter
    new_content = re.sub(
        r'type:\s*placeholder',
        'type: document',
        content
    )
    new_content = re.sub(
        r'status:\s*pending',
        'status: active',
        new_content
    )

    # 添加转正记录
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_content += f"\n\n> 转正时间: {timestamp}\n> 转正方式: 自动转正"

    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"[OK] 已转正: {placeholder['rel_path']}")
    return True

def main():
    import argparse
    parser = argparse.ArgumentParser(description="占位文件转正")
    parser.add_argument("--promote", help="转正指定文件")
    parser.add_argument("--auto", action="store_true", help="自动转正所有可转正的文件")
    parser.add_argument("--list", action="store_true", help="列出所有占位文件")
    args = parser.parse_args()

    if args.list:
        placeholders = scan_placeholders()
        print(f"[INFO] 找到 {len(placeholders)} 个占位文件")
        for p in placeholders:
            ready, reason = is_ready_for_promotion(p)
            status = "✅" if ready else "⏳"
            print(f"  {status} {p['rel_path']} - {reason if not ready else '可转正'}")
        return

    if args.promote:
        placeholders = scan_placeholders()
        target = args.promote
        for p in placeholders:
            if target in p["rel_path"] or target == os.path.basename(p["path"]):
                ready, reason = is_ready_for_promotion(p)
                if ready:
                    promote_placeholder(p)
                else:
                    print(f"[ERROR] 不可转正: {reason}")
                return
        print(f"[ERROR] 未找到: {target}")
        return

    if args.auto:
        placeholders = scan_placeholders()
        promoted = 0
        for p in placeholders:
            ready, reason = is_ready_for_promotion(p)
            if ready:
                if promote_placeholder(p):
                    promoted += 1
        print(f"[OK] 自动转正完成: {promoted} 个")
        return

    # 默认：列出所有占位文件
    placeholders = scan_placeholders()
    print(f"[INFO] 找到 {len(placeholders)} 个占位文件")
    for p in placeholders:
        ready, reason = is_ready_for_promotion(p)
        status = "✅" if ready else "⏳"
        print(f"  {status} {p['rel_path']}")

if __name__ == "__main__":
    main()