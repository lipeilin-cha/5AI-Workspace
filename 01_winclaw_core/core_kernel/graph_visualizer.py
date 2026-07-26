#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
graph_visualizer.py — v1.5 Phase 4.1
生成知识版图：拓扑景观可视化 + 集群着色

用法:
  python graph_visualizer.py --landscape   # 全域景观图
  python graph_visualizer.py --domain X    # 单域子图
"""

import re, json
from datetime import datetime
from pathlib import Path
import networkx as nx

WIKI_MAPS = Path(r"C:\WinClaw_Vault\wiki\maps")
REPORTS = Path(r"C:\WinClaw_Vault\_metrics\reports")

DOMAIN_COLORS = {
    "contract_mgmt": "#d4e6f1",  # 浅蓝
    "procurement":   "#d5f5e3",  # 浅绿
    "bidding":       "#fadbd8",  # 浅红
    "finance":       "#fdebd0",  # 浅橙
    "unknown":       "#ebdef0",  # 浅紫
}

DOMAIN_LABELS = {
    "contract_mgmt": "合同",
    "procurement":   "采购",
    "bidding":       "投标",
    "finance":       "经营",
}

NODE_BORDER = {
    "contract_mgmt": "#2980b9",
    "procurement":   "#27ae60",
    "bidding":       "#e74c3c",
    "finance":       "#e67e22",
    "unknown":       "#8e44ad",
}


def load_graph():
    gpath = WIKI_MAPS / "knowledge_topology.graphml"
    G = nx.read_graphml(str(gpath))
    return G


def short_id(node):
    s = node.replace("\\", "/").split("/")[-1].replace(".md", "")
    s = re.sub(r'[^\u4e00-\u9fff\w]', '', s)
    if len(s) > 20:
        s = s[:20]
    if s and s[0].isdigit():
        s = "n" + s
    return s.replace(" ", "")


def generate_landscape(G):
    """全域景观图：六大集群着色，强/弱边区分"""
    lines = []
    lines.append("```mermaid")
    lines.append("graph LR")
    lines.append("")

    # Group nodes by domain
    domains = {}
    for node, attr in G.nodes(data=True):
        d = attr.get("domain", "unknown")
        domains.setdefault(d, []).append(node)

    # Limit to top-degree nodes per domain for readability
    selected_nodes = set()
    for d, nodes in sorted(domains.items(), key=lambda x: -len(x[1])):
        sub = G.subgraph(nodes)
        deg = sorted(sub.degree, key=lambda x: -x[1])
        keep = 30 if d in ("contract_mgmt", "procurement") else 20
        selected_nodes.update(n for n, _ in deg[:keep])

    # Node definitions with domain color
    node_id_map = {}
    for node in sorted(selected_nodes):
        d = G.nodes[node].get("domain", "unknown")
        sid = short_id(node)
        if sid in node_id_map.values():
            sid = sid + "_" + str(hash(node) % 100)
        node_id_map[node] = sid
        label = node.replace("\\", "/").split("/")[-1].replace(".md", "")[:20]
        color = DOMAIN_COLORS.get(d, "#ebdef0")
        border = NODE_BORDER.get(d, "#8e44ad")
        lines.append(f'    {sid}["{label}"]')
        lines.append(f'    style {sid} fill:{color},stroke:{border},stroke-width:2')

    # Edges
    edge_idx = 0
    for u, v, attr in G.edges(data=True):
        if u not in node_id_map or v not in node_id_map:
            continue
        su, sv = node_id_map[u], node_id_map[v]
        f1 = float(attr.get("f1", 0))
        cos = float(attr.get("cosine_similarity", 0))
        strength = "strong" if f1 >= 0.7 else ("weak" if f1 >= 0.4 else "minimal")
        label = f"|{cos:.2f}|"
        line_style = "stroke:#2c3e50,stroke-width:2" if strength == "strong" else "stroke:#95a5a6,stroke-width:1,stroke-dasharray:5,5"
        lines.append(f'    {su} --{label} {sv}')
        if strength == "weak":
            lines.append(f'    linkStyle {edge_idx} {line_style}')
        edge_idx += 1

    lines.append("```")
    return "\n".join(lines), selected_nodes


def generate_domain_subgraph(G, domain_filter):
    """单域子图：指定域的所有节点+强关联"""
    lines = []
    lines.append("```mermaid")
    lines.append("graph LR")
    lines.append("")

    domain_nodes = [n for n, a in G.nodes(data=True) if a.get("domain") == domain_filter]
    if not domain_nodes:
        lines.append("```")
        return "\n".join(lines)

    # Limit node count
    if len(domain_nodes) > 50:
        sub = G.subgraph(domain_nodes)
        deg = sorted(sub.degree, key=lambda x: -x[1])
        domain_nodes = [n for n, _ in deg[:50]]

    node_set = set(domain_nodes)
    node_id_map = {}
    for node in sorted(domain_nodes):
        sid = short_id(node)
        if sid in node_id_map.values():
            sid = sid + "_" + str(hash(node) % 100)
        node_id_map[node] = sid
        label = node.replace("\\", "/").split("/")[-1].replace(".md", "")[:25]
        color = DOMAIN_COLORS.get(domain_filter, "#ebdef0")
        border = NODE_BORDER.get(domain_filter, "#8e44ad")
        lines.append(f'    {sid}["{label}"]')
        lines.append(f'    style {sid} fill:{color},stroke:{border},stroke-width:2')

    edge_idx = 0
    for u, v, attr in G.edges(data=True):
        if u not in node_set or v not in node_set:
            continue
        su, sv = node_id_map.get(u, ""), node_id_map.get(v, "")
        if not su or not sv:
            continue
        cos = float(attr.get("cosine_similarity", 0))
        lines.append(f'    {su} -->|{cos:.2f}| {sv}')

    lines.append("```")
    return "\n".join(lines)


def generate_report(G, mermaid, selected_nodes):
    """生成完整景观报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    domains = {}
    for n, a in G.nodes(data=True):
        d = a.get("domain", "unknown")
        domains.setdefault(d, []).append(n)

    lines = []
    lines.append("# 知识版图 — WinClaw v1.5 Phase 4.1")
    lines.append(f"**生成时间**: {now}")
    lines.append("")
    lines.append("## 全局概览")
    lines.append(f"| 指标 | 数值 |")
    lines.append(f"|:---|---:|")
    lines.append(f"| 总节点 | {G.number_of_nodes()} |")
    lines.append(f"| 总边数 | {G.number_of_edges()} |")
    lines.append(f"| 集群数 | {len(domains)} |")
    lines.append("")

    lines.append("### 六大集群统计")
    lines.append("")
    lines.append("| 集群 | 域 | 节点数 | 着色 |")
    lines.append("|:---:|:---|---:|:---:|")
    domain_order = [
        ("contract_mgmt", "合同", "🟦"),
        ("procurement", "采购", "🟩"),
        ("bidding", "投标", "🟥"),
        ("finance", "经营", "🟧"),
    ]
    for dkey, label, emoji in domain_order:
        count = len(domains.get(dkey, []))
        lines.append(f"| {emoji} {label} | {dkey} | {count} | {DOMAIN_COLORS.get(dkey, '?')} |")
    lines.append("")

    # Edge strength
    strong = sum(1 for _,_,a in G.edges(data=True) if float(a.get("f1", 0)) >= 0.7)
    weak = sum(1 for _,_,a in G.edges(data=True) if 0.4 <= float(a.get("f1", 0)) < 0.7)
    lines.append(f"**边强度**: 强(F1≥0.7)={strong} | 弱(0.4≤F1<0.7)={weak}")
    lines.append("")
    lines.append("**图例**:")
    lines.append("- 🟦 合同管理 | 🟩 采购管理 | 🟥 投标管理 | 🟧 经营分析")
    lines.append("- 实线: 强关联 (F1≥0.7) | 虚线: 弱关联 (F1 0.4-0.7)")
    lines.append("- 当前展示 Top-100 节点（按连通度排序），完整 462 节点见拓扑源文件")
    lines.append("")

    lines.append("## Mermaid 全景图")
    lines.append("")
    lines.append(mermaid)
    lines.append("")

    # Per-domain subgraphs
    lines.append("## 单域子图")
    for dkey, label, _ in domain_order:
        if dkey in domains:
            lines.append(f"### {label}（{len(domains[dkey])} 节点）")
            lines.append("")
            sub = generate_domain_subgraph(G, dkey)
            lines.append(sub)
            lines.append("")
            # List top 10 files
            subg = G.subgraph(domains[dkey])
            deg = sorted(subg.degree, key=lambda x: -x[1])
            lines.append("**核心文件**（按连通度排序）:")
            for node, d in deg[:8]:
                fname = node.replace("\\", "/").split("/")[-1].replace(".md", "")[:35]
                lines.append(f"- {fname} (degree={d})")
            lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.5 graph_visualizer · 知识版图*")
    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--landscape", action="store_true")
    parser.add_argument("--domain", type=str)
    args = parser.parse_args()

    print("[viz] 加载拓扑图...")
    G = load_graph()
    print(f"[viz] {G.number_of_nodes()} 节点, {G.number_of_edges()} 边")

    if args.domain:
        print(f"[viz] 生成 {args.domain} 域子图...")
        mermaid = generate_domain_subgraph(G, args.domain)
        safe = args.domain.replace("-", "_")
        out = WIKI_MAPS / f"{safe}_subgraph.mermaid"
        out.write_text(mermaid, encoding="utf-8")
        print(f"[viz] ✅ {out}")
        return

    print("[viz] 生成全域景观图...")
    mermaid, selected = generate_landscape(G)
    print(f"[viz] 景观图含 {len(selected)} 个节点")

    report = generate_report(G, mermaid, selected)
    report_path = WIKI_MAPS / "knowledge_landscape_v1.5.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"[viz] ✅ 知识版图已生成: {report_path}")

    # Also save raw mermaid
    mermaid_path = WIKI_MAPS / "knowledge_landscape_v1.5.mermaid"
    mermaid_path.write_text(mermaid, encoding="utf-8")
    print(f"[viz] ✅ Mermaid 文件: {mermaid_path}")

    # Summary stats
    domains = {}
    for n, a in G.nodes(data=True):
        d = a.get("domain", "unknown")
        domains.setdefault(d, []).append(n)
    print(f"\n[viz] 集群统计:")
    for d, nodes in sorted(domains.items(), key=lambda x: -len(x[1])):
        print(f"  {d}: {len(nodes)}")
    print(f"[viz] ✅ Step 1 完成")


if __name__ == "__main__":
    main()
