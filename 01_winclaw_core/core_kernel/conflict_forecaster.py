#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conflict_forecaster.py — WinClaw v1.5 Phase 3 Task 2
冲突引爆点预测（仅预警，无 ADR）

输入: knowledge_topology.graphml + 66个己处理冲突列表
扫描未标记为冲突的文件对，识别：
1. 准冲突：Cosine > 0.85 且同 Domain，未列入 B/C 类冲突
2. 孤岛节点：入链数为 0 且 trust_level: L1

输出: _staging/potential_conflicts_forecast.md
约束: 仅预警列表，严禁生成 ADR
"""

import json, re, yaml
from datetime import datetime
from pathlib import Path
import networkx as nx

WIKI_MAPS = Path(r"C:\WinClaw_Vault\wiki\maps")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
APPROVED = Path(r"C:\WinClaw_Vault\_approved")


def load_topology():
    gpath = WIKI_MAPS / "knowledge_topology.graphml"
    if not gpath.exists():
        return None
    G = nx.read_graphml(str(gpath))
    return G


def load_handled_conflicts():
    """加载 Phase 2 已处理的 66 个冲突文件路径"""
    path = EVAL_DIR / "arbitration_result.json"
    if not path.exists():
        return set()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return set(data.get("results", {}).keys())


def load_classification():
    """加载 conflict_classifier 的分类以获取 B/C 名单"""
    path = EVAL_DIR / "conflict_classification.json"
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    print("[forecaster] 加载拓扑图...")
    G = load_topology()
    if G is None:
        print("[forecaster] ❌ topology.graphml 不存在")
        return
    print(f"[forecaster] {G.number_of_nodes()} 节点, {G.number_of_edges()} 边")

    print("[forecaster] 加载已处理冲突列表...")
    handled = load_handled_conflicts()
    print(f"[forecaster] {len(handled)} 个已处理冲突")

    print("[forecaster] 加载分类数据...")
    classification = load_classification()
    class_data = classification.get("classification", {})
    # 获取B类和C类冲突文件
    bc_conflicts = set()
    for rel, info in class_data.items():
        if info.get("category") in ("B", "C"):
            bc_conflicts.add(rel)
            for peer in info.get("C_peers", []):
                bc_conflicts.add(peer)
    print(f"[forecaster] B/C 类冲突: {len(bc_conflicts)} 文件")

    # ========== 准冲突检测 ==========
    near_conflicts = []
    for u, v, attr in G.edges(data=True):
        # 跳过已处理的冲突边
        if u in handled or v in handled:
            continue
        if u in bc_conflicts or v in bc_conflicts:
            continue

        cosine = float(attr.get("cosine_similarity", 0))
        f1 = float(attr.get("f1", 0))
        precision = float(attr.get("precision", 0))

        # 准冲突: Cosine > 0.85
        if cosine > 0.85:
            # 检查是否同 Domain
            dom_u = G.nodes[u].get("domain", "")
            dom_v = G.nodes[v].get("domain", "")
            if dom_u and dom_v and dom_u == dom_v:
                near_conflicts.append({
                    "source": u,
                    "target": v,
                    "cosine": cosine,
                    "f1": f1,
                    "precision": precision,
                    "domain": dom_u,
                })

    # 排序
    near_conflicts.sort(key=lambda x: -x["cosine"])

    # ========== 孤岛节点检测 ==========
    island_nodes = []
    for node in G.nodes():
        # 跳过已处理的
        if node in handled:
            continue

        deg = G.degree(node)
        dom = G.nodes[node].get("domain", "")
        # 孤岛: degree 为 0 或 1 且未在处理过的冲突中
        if deg <= 1:
            island_nodes.append({
                "node": node,
                "degree": deg,
                "domain": dom,
            })

    island_nodes.sort(key=lambda x: x["degree"])

    print(f"\n[forecaster] 检测结果:")
    print(f"  准冲突（Cos>0.85 同域）: {len(near_conflicts)} 对")
    for nc in near_conflicts[:5]:
        su = nc["source"].replace("\\", "/").split("/")[-1][:30]
        sv = nc["target"].replace("\\", "/").split("/")[-1][:30]
        print(f"    {su} <-> {sv}  Cos={nc['cosine']:.4f}")

    print(f"  孤岛节点（degree≤1）: {len(island_nodes)}")
    for ins in island_nodes[:5]:
        s = ins["node"].replace("\\", "/").split("/")[-1][:30]
        print(f"    {s}  deg={ins['degree']}")

    # ========== 生成报告（仅预警） ==========
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 潜在冲突预警报告 — WinClaw v1.5 Phase 3")
    lines.append(f"**生成时间**: {now}")
    lines.append("")
    lines.append(f"**声明**: 本报告仅预警，不构成 ADR。冲突裁定权归 Phase 2 arbitrator。")
    lines.append("")
    lines.append(f"**拓扑规模**: {G.number_of_nodes()} 节点, {G.number_of_edges()} 边")
    lines.append(f"**已处理冲突**: {len(handled)} 项 (Phase 2)")
    lines.append("")

    lines.append("## 准冲突对（Cosine > 0.85 且同域）")
    lines.append("")
    lines.append("| # | 域 | 文件A | 文件B | Cosine | F1 | 精度 |")
    lines.append("|:---:|:---:|:---|:---|---:|:---:|:---:|")
    for i, nc in enumerate(near_conflicts, 1):
        sa = nc["source"].replace("\\", "/").split("/")[-1][:25]
        sb = nc["target"].replace("\\", "/").split("/")[-1][:25]
        lines.append(f"| {i} | {nc['domain']} | {sa} | {sb} | {nc['cosine']:.4f} | {nc['f1']:.4f} | {nc['precision']:.4f} |")
    if not near_conflicts:
        lines.append("| - | - | 无准冲突对 | - | - | - | - |")
    lines.append("")
    lines.append(f"**建议操作**: 准冲突对可纳入下次大版本治理的候选范围")
    lines.append("")

    lines.append("## 孤岛节点（degree ≤ 1）")
    lines.append("")
    lines.append("| # | 域 | 文件 | Degree |")
    lines.append("|:---:|:---:|:---|---:|")
    for i, ins in enumerate(island_nodes, 1):
        s = ins["node"].replace("\\", "/").split("/")[-1][:35]
        lines.append(f"| {i} | {ins['domain']} | {s} | {ins['degree']} |")
    if not island_nodes:
        lines.append("| - | - | 无孤岛节点 | - |")
    lines.append("")
    lines.append(f"**建议操作**: 孤岛节点缺乏关联关系，建议增加 cross-reference 或检查是否应归档")
    lines.append("")

    lines.append("## 风险分布")
    risk_high = sum(1 for nc in near_conflicts if nc["cosine"] > 0.95)
    risk_med = sum(1 for nc in near_conflicts if 0.90 < nc["cosine"] <= 0.95)
    risk_low = sum(1 for nc in near_conflicts if nc["cosine"] <= 0.90)
    lines.append(f"- 🔴 高（Cos>0.95）: {risk_high} 对")
    lines.append(f"- 🟡 中（Cos 0.90–0.95）: {risk_med} 对")
    lines.append(f"- 🟢 低（Cos 0.85–0.90）: {risk_low} 对")
    lines.append(f"- 🏝️ 孤岛节点: {len(island_nodes)} 个")
    lines.append("")

    lines.append("---")
    lines.append("*仅预警，无 ADR | WinClaw v1.5 conflict_forecaster · 哨兵模式*")

    report_path = STAGING / "potential_conflicts_forecast.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[forecaster] 报告已生成: {report_path}")
    print(f"[forecaster] 发现 {len(near_conflicts)} 准冲突对, {len(island_nodes)} 孤岛节点")


if __name__ == "__main__":
    main()
