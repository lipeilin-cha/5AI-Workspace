#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
knowledge_map.py - 知识地图生成

功能：
1. 从索引读取知识节点和关系
2. 生成知识图谱（Mermaid格式）
3. 按域/类型/信任等级分组
4. 输出可视化地图

用法：
    python knowledge_map.py                    # 生成知识地图
    python knowledge_map.py --depth 3          # 指定关联深度
    python knowledge_map.py --output md        # 输出Markdown
    python knowledge_map.py --output json      # 输出JSON

路径：
    索引: C:\\WinClaw_Vault\\cross_index\\index.json
    输出: C:\\WinClaw_Vault\\wiki\\maps\\graph.md
"""

import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
INDEX_PATH = os.path.join(WINCLAW_HOME, "cross_index", "index.json")
OUTPUT_DIR = os.path.join(WINCLAW_HOME, "wiki", "maps")

def count_edges_from_files():
    """索引无边数据时回退：扫描 _approved 下 md 文件 frontmatter 的 relates 统计边数"""
    n = 0
    base = os.path.join(WINCLAW_HOME, "_approved")
    for root, _, files in os.walk(base):
        for fn in files:
            if not fn.endswith(".md"):
                continue
            try:
                txt = open(os.path.join(root, fn), encoding="utf-8").read()
            except Exception:
                continue
            m = re.search(r"^relates:\s*(.+)$", txt, re.M)
            if not m:
                continue
            val = m.group(1).strip()
            if not val or val == "[]":
                continue
            if val.startswith("["):
                n += max(0, val.count(",") + 1)
            else:
                n += 1
            n += len(re.findall(r"^\s+-\s+", txt, re.M))
    return n


def count_references(nodes, edges):
    """引用计数（入边数 in-degree）：统计每个节点被其他节点 relates 引用的次数。

    返回 dict: {node_id: ref_count}。引用 ≥3 次的节点视为"高频引用"
    （对应白皮书 §3.1.3-3 知识引用≥3次自动晋升候选）。
    索引无边数据时回退到扫描文件 relates 字段。
    """
    refs = defaultdict(int)
    if edges:
        for e in edges:
            to_id = e.get("to")
            if to_id and to_id in nodes:
                refs[to_id] += 1
        return refs
    # 回退：扫描 _approved 下 md 文件 frontmatter 的 relates，统计每个目标被引用次数
    base = os.path.join(WINCLAW_HOME, "_approved")
    for root, _, files in os.walk(base):
        for fn in files:
            if not fn.endswith(".md"):
                continue
            try:
                txt = open(os.path.join(root, fn), encoding="utf-8").read()
            except Exception:
                continue
            m = re.search(r"^relates:\s*(.+)$", txt, re.M)
            if not m:
                continue
            val = m.group(1).strip()
            if not val or val == "[]":
                continue
            # 提取 relates 目标列表
            if val.startswith("["):
                # ["a", "b"] 或 [a, b]
                targets = re.findall(r"[\"']?([^\"',\[\]]+)[\"']?", val[1:-1])
            else:
                # 缩进列表或单值
                targets = re.findall(r"^\s+-\s+([^\n]+)", txt[val_start(txt, m):], re.M) if False else []
                # 简化：单值视为一个目标
                targets = [val]
            for t in targets:
                t = t.strip()
                if t:
                    refs[t] += 1
    return refs


def val_start(txt, m):
    """辅助：返回 relates 匹配行的下一行偏移（用于缩进列表提取）"""
    return m.end()


def load_index():
    """加载索引，兼容两种格式：{nodes, edges} 与 rebuild 的 {path: info}"""
    if not os.path.exists(INDEX_PATH):
        print("[ERROR] 索引文件不存在，请先运行 rebuild_cross_index.py")
        return None
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "nodes" in data and "edges" in data:
        return data
    # rebuild_cross_index 格式：{path: {frontmatter}} → 构造 nodes/edges
    nodes, edges = {}, []
    for path, info in data.items():
        nid = info.get("id") or path
        nodes[nid] = info
        for rel in (info.get("relates") or []):
            edges.append({"from": nid, "to": rel})
    return {"nodes": nodes, "edges": edges}

def generate_mermaid(nodes, edges, max_nodes=100):
    """生成 Mermaid 格式图"""
    lines = ["```mermaid", "graph TD"]

    # 颜色映射
    color_map = {
        "L0": "#ffcc99",
        "L1": "#99ccff",
        "L2": "#99ff99"
    }

    # 节点样式
    count = 0
    for node_id, info in list(nodes.items())[:max_nodes]:
        label = info.get("title", node_id)
        trust = info.get("trust_level", "L0")
        color = color_map.get(trust, "#cccccc")
        lines.append(f'    {node_id}["{label}"]:::type_{info.get("type", "unknown")}')
        count += 1

    # 边
    for edge in edges[:max_nodes * 2]:
        from_id = edge.get("from")
        to_id = edge.get("to")
        if from_id in nodes and to_id in nodes:
            lines.append(f'    {from_id} -->|relates| {to_id}')

    lines.append("```")
    return "\n".join(lines)

def generate_summary(nodes, edges):
    """生成摘要统计"""
    summary = {
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "by_type": defaultdict(int),
        "by_domain": defaultdict(int),
        "by_trust": defaultdict(int),
        "by_status": defaultdict(int)
    }

    for node_id, info in nodes.items():
        summary["by_type"][info.get("type", "unknown")] += 1
        summary["by_domain"][info.get("domain", "unknown")] += 1
        summary["by_trust"][info.get("trust_level", "L0")] += 1
        summary["by_status"][info.get("status", "unknown")] += 1

    return summary

def main():
    import argparse
    parser = argparse.ArgumentParser(description="知识地图生成")
    parser.add_argument("--depth", type=int, default=3, help="关联深度")
    parser.add_argument("--output", choices=["md", "json"], default="md", help="输出格式")
    parser.add_argument("--stats", action="store_true", help="仅输出节点/边统计（供 §4.6-4 验证）")
    parser.add_argument("--refs", action="store_true", help="输出引用计数（入边数）与晋升候选（供 §3.1.3-3 验证）")
    args = parser.parse_args()

    index = load_index()
    if not index:
        sys.exit(1)

    nodes = index.get("nodes", {})
    edges = index.get("edges", [])

    if args.stats:
        edges_n = len(edges)
        if edges_n == 0:
            edges_n = count_edges_from_files()
        print(f"NODES={len(nodes)} EDGES={edges_n}")
        sys.exit(0)

    if args.refs:
        refs = count_references(nodes, edges)
        total = sum(refs.values())
        prom = [(nid, c) for nid, c in refs.items() if c >= 3]
        prom.sort(key=lambda x: -x[1])
        top = sorted(refs.items(), key=lambda x: -x[1])[:10]
        print(f"REFS_TOTAL={total} NODES_WITH_REFS={len(refs)} PROMOTABLE_GE3={len(prom)}")
        for nid, c in top:
            print(f"  REF {c}x {nid}")
        if prom:
            print("PROMOTABLE:")
            for nid, c in prom:
                print(f"  {nid} ({c}x)")
        sys.exit(0)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if args.output == "json":
        output_path = os.path.join(OUTPUT_DIR, "graph.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
        print(f"[OK] JSON 地图已生成: {output_path}")
    else:
        summary = generate_summary(nodes, edges)
        lines = [
            f"# 知识地图 - {datetime.now().strftime('%Y-%m-%d')}",
            "",
            "## 统计摘要",
            "",
            f"- 总节点: {summary['total_nodes']}",
            f"- 总边数: {summary['total_edges']}",
            "",
            "### 按类型",
            "",
        ]
        for t, count in sorted(summary["by_type"].items(), key=lambda x: -x[1]):
            lines.append(f"- {t}: {count}")

        lines.extend([
            "",
            "### 按域",
            "",
        ])
        for d, count in sorted(summary["by_domain"].items(), key=lambda x: -x[1]):
            lines.append(f"- {d}: {count}")

        lines.extend([
            "",
            "### 按信任等级",
            "",
        ])
        for t, count in sorted(summary["by_trust"].items()):
            lines.append(f"- {t}: {count}")

        lines.extend([
            "",
            "## 关联图",
            "",
            generate_mermaid(nodes, edges)
        ])

        output_path = os.path.join(OUTPUT_DIR, "graph.md")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        print(f"[OK] Markdown 地图已生成: {output_path}")

if __name__ == "__main__":
    main()