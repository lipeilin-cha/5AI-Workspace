#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
graph_visualizer.py — WinClaw v1.5 Phase 2 Task 4
拓扑图可视化工具

读取 knowledge_topology.graphml + arbitration_result.json，
为指定域生成 Mermaid 流程图，高亮冲突节点（红色）与强关联边（绿色）。

用法:
  python graph_visualizer.py                               # 全域 Mermaid
  python graph_visualizer.py --domain contract_mgmt        # 单域子图
  python graph_visualizer.py --top-n 20                    # Top-N 节点
"""

import os, re, json
from datetime import datetime
from pathlib import Path
from xml.etree.ElementTree import parse as xml_parse

import networkx as nx

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
WIKI_MAPS = Path(r"C:\WinClaw_Vault\wiki\maps")
REPORTS = Path(r"C:\WinClaw_Vault\_metrics\reports")
STAGING = Path(r"C:\WinClaw_Vault\_staging")


def load_graphml(path=None):
    if path is None:
        path = WIKI_MAPS / "knowledge_topology.graphml"
    G = nx.read_graphml(str(path))
    return G


def load_arbitration():
    path = EVAL_DIR / "arbitration_result.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_conflict_files():
    """获取所有冲突文件的 stem 列表"""
    path = EVAL_DIR / "arbitration_result.json"
    if not path.exists():
        return set()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return set(data.get("results", {}).keys())


def generate_mermaid(G, conflict_files, domain_filter=None, top_n=None):
    """
    生成 Mermaid 流程图。
    - 冲突节点标红
    - Cosine > 0.9 边标绿
    """
    lines = []
    lines.append("```mermaid")
    lines.append("graph LR")
    lines.append("")

    nodes_to_include = set()
    if domain_filter:
        for node, attr in G.nodes(data=True):
            if attr.get("domain") == domain_filter:
                nodes_to_include.add(node)
    elif top_n:
        # 取 Top-N 边最多的节点
        degrees = sorted(G.degree, key=lambda x: -x[1])
        nodes_to_include = {n for n, _ in degrees[:top_n]}
    else:
        nodes_to_include = set(G.nodes())

    # 如果域过滤后节点太多，限制
    if len(nodes_to_include) > 50:
        sub_ids = list(nodes_to_include)
        subnet = G.subgraph(sub_ids)
        degrees = sorted(subnet.degree, key=lambda x: -x[1])
        nodes_to_include = {n for n, _ in degrees[:50]}

    # 对长节点名做缩写
    def short_id(node):
        s = node.replace("\\", "/").split("/")[-1].replace(".md", "")
        s = re.sub(r'[^\u4e00-\u9fff\w]', '', s)
        if len(s) > 20:
            s = s[:20]
        # Mermaid 不允许特殊字符开头的节点名
        if s and s[0].isdigit():
            s = "n" + s
        return s

    # 节点映射
    node_map = {}
    for node in nodes_to_include:
        sid = short_id(node)
        domain = G.nodes[node].get("domain", "?")
        is_conflict = any(node.endswith(c) or c.endswith(node) for c in conflict_files)
        style = f"fill:#ff6666,stroke:#333" if is_conflict else f"fill:#aaddff,stroke:#333"
        node_map[node] = sid
        lines.append(f"    {sid}[\"{sid}: {domain}\"]")
        lines.append(f"    style {sid} {style}")

    # 边
    edge_count = 0
    for u, v, attr in G.edges(data=True):
        if u not in nodes_to_include or v not in nodes_to_include:
            continue
        cos = float(attr.get("cosine_similarity", 0))
        if cos < 0.5:
            continue
        su = node_map[u]
        sv = node_map[v]
        edge_style = f"stroke:#33cc33,stroke-width:2" if cos > 0.9 else ""
        lines.append(f"    {su} -->|{cos:.2f}| {sv}")
        if edge_style:
            lines.append(f"    linkStyle {edge_count} {edge_style}")
        edge_count += 1

    lines.append("```")
    return "\n".join(lines)


def generate_report(G, conflict_files, domain_filter=None):
    """生成可视化报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    domain_label = domain_filter or "全部"

    mermaid = generate_mermaid(G, conflict_files, domain_filter=domain_filter)

    lines = []
    lines.append(f"# 知识拓扑可视化 — WinClaw v1.5 Phase 2")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**域**: {domain_label}")
    lines.append(f"**总节点**: {G.number_of_nodes()} | **总边数**: {G.number_of_edges()}")
    lines.append("")
    lines.append("**图例**:")
    lines.append("- 🔴 红色节点 = 冲突文件（has_structural_conflict）")
    lines.append("- 🟢 绿色边 = 强关联（Cosine > 0.9）")
    lines.append("")

    if domain_filter:
        sub_nodes = [n for n, a in G.nodes(data=True) if a.get("domain") == domain_filter]
        lines.append(f"**子图**: {len(sub_nodes)} 个 {domain_filter} 域节点")
        lines.append("")

    lines.append(mermaid)
    lines.append("")
    lines.append("---")
    lines.append("*WinClaw v1.5 graph_visualizer · 拓扑可视化*")

    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.5 拓扑可视化")
    parser.add_argument("--domain", help="单域子图")
    parser.add_argument("--top-n", type=int, help="Top-N 节点")
    args = parser.parse_args()

    print("[visualizer] 加载 GraphML 拓扑图...")
    G = load_graphml()
    print(f"[visualizer] {G.number_of_nodes()} 节点, {G.number_of_edges()} 边")

    print("[visualizer] 加载冲突列表...")
    conflict_files = get_conflict_files()
    print(f"[visualizer] {len(conflict_files)} 个冲突文件")

    if args.domain:
        # 单域子图
        print(f"[visualizer] 生成 {args.domain} 域子图...")
        report = generate_report(G, conflict_files, domain_filter=args.domain)
        safe_domain = args.domain.replace("-", "_")
        report_path = WIKI_MAPS / f"{safe_domain}_subgraph_2026.md"
        report_path.write_text(report, encoding="utf-8")
        print(f"[visualizer] 子图已生成: {report_path}")

        # 同时输出为独立 Mermaid 文件
        mermaid = generate_mermaid(G, conflict_files, domain_filter=args.domain)
        mermaid_path = WIKI_MAPS / f"{safe_domain}_subgraph_2026.mermaid"
        mermaid_path.write_text(mermaid, encoding="utf-8")
        print(f"[visualizer] Mermaid 文件: {mermaid_path}")

    if args.top_n:
        report = generate_mermaid(G, conflict_files, top_n=args.top_n)
        report_path = WIKI_MAPS / f"top{args.top_n}_subgraph.mermaid"
        report_path.write_text(report, encoding="utf-8")
        print(f"[visualizer] Top-{args.top_n} 子图: {report_path}")
    elif not args.domain:
        # 全量报告
        report = generate_report(G, conflict_files)
        report_path = REPORTS / "topology_visualization.md"
        report_path.write_text(report, encoding="utf-8")
        print(f"[visualizer] 全域报告: {report_path}")

    print(f"\n[visualizer] OK")


if __name__ == "__main__":
    main()
