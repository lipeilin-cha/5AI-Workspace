#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
orphan_node_tracker.py - 孤立节点追踪

功能：
1. 扫描知识库中的孤立节点
2. 记录到追踪文件
3. 定期更新转正进度

用法：
    python orphan_node_tracker.py              # 扫描并更新
    python orphan_node_tracker.py --report     # 生成报告
"""

import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED_DIR = os.path.join(WINCLAW_HOME, "_approved")
INDEX_PATH = os.path.join(WINCLAW_HOME, "cross_index", "index.json")
TRACKING_PATH = os.path.join(WINCLAW_HOME, "_metrics", "reports", "orphan_nodes_tracking.md")

def load_index():
    if not os.path.exists(INDEX_PATH):
        return {}
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def find_orphans():
    """查找孤立节点"""
    index = load_index()
    nodes = index.get("nodes", {})
    edges = index.get("edges", [])

    # 收集所有被引用的节点
    referenced = set()
    for edge in edges:
        referenced.add(edge.get("from", ""))
        referenced.add(edge.get("to", ""))

    # 找出孤立节点（未被引用且不引用他人）
    orphans = {}
    for node_id, info in nodes.items():
        if node_id not in referenced:
            orphans[node_id] = info

    return orphans

def generate_report(orphans):
    """生成报告"""
    total = len(orphans)

    os.makedirs(os.path.dirname(TRACKING_PATH), exist_ok=True)

    lines = [
        f"# 孤立节点追踪报告",
        "",
        f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**孤立节点总数**: {total}",
        "",
        "## 按类型分类",
        ""
    ]

    by_type = defaultdict(int)
    for info in orphans.values():
        by_type[info.get("type", "unknown")] += 1

    for t, count in sorted(by_type.items(), key=lambda x: -x[1]):
        lines.append(f"- {t}: {count}")

    lines.extend([
        "",
        "## 按域分类",
        ""
    ])

    by_domain = defaultdict(int)
    for info in orphans.values():
        by_domain[info.get("domain", "unknown")] += 1

    for d, count in sorted(by_domain.items(), key=lambda x: -x[1]):
        lines.append(f"- {d}: {count}")

    lines.extend([
        "",
        "## 前20个孤立节点",
        "",
        "| ID | 标题 | 类型 | 域 |",
        "|:---|:---|:---:|:---:|"
    ])

    for node_id, info in list(orphans.items())[:20]:
        lines.append(f"| {node_id} | {info.get('title', '')} | {info.get('type', 'unknown')} | {info.get('domain', 'unknown')} |")

    lines.extend([
        "",
        "---",
        "*建议: 优先转正 L1 信任等级的孤立节点*"
    ])

    with open(TRACKING_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return total

def main():
    orphans = find_orphans()
    total = generate_report(orphans)
    print(f"[OK] 孤立节点追踪完成: {total} 个")

if __name__ == "__main__":
    main()