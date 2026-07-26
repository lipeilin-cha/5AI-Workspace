#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conflict_classifier.py — WinClaw v1.5 Phase 2 Task 1
冲突分类器（定性层）

读取 conflict_prioritization 输出的 66 个冲突项，
结合 cognitive_mapper 的拓扑数据，分类为 A/B/C 三类。

分类规则：
  A类（同名异义）：不同 domain 的同名/同ID文件
  B类（版本迭代）：含版本号(v1/v2)或状态词(试行/正式/试行版/正式版)
  C类（重复冗余）：Cosine > 0.95 且 domain 相同（高语义相似但非版本关系）

输出：
  - _metrics/reports/conflict_classification_66.md
  - _staging/adr_config.json（供 Task 2 仲裁器使用）
"""

import os, re, json
from datetime import datetime
from pathlib import Path

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
REPORTS = Path(r"C:\WinClaw_Vault\_metrics\reports")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)

# B类关键词
VERSION_PATTERNS = [
    r'v\d+', r'V\d+', r'版本', r'version', r'\d+\.\d+',
    r'试行', r'正式', r'试行版', r'正式版',
    r'草案', r'终版', r'终稿', r'初稿',
]


def load_prioritization():
    files = sorted(EVAL_DIR.glob("prioritization_raw_*.json"))
    if not files:
        return []
    with open(files[-1], "r", encoding="utf-8") as f:
        return json.load(f)


def load_cognitive_map():
    """从最新 cognitive_map 加载 top_relations（含 cosine）"""
    files = sorted(EVAL_DIR.glob("cognitive_map_*.json"))
    if not files:
        return [], {}
    with open(files[-1], "r", encoding="utf-8") as f:
        data = json.load(f)

    # Build lookup: (src, tgt) -> cosine
    pair_lookup = {}
    for rel in data.get("top_relations", []):
        pair_lookup[(rel["source"], rel["target"])] = rel
        pair_lookup[(rel["target"], rel["source"])] = rel  # symmetric

    return data.get("top_relations", []), pair_lookup


def get_domain(rel_path):
    if "/" in rel_path:
        return rel_path.split("/")[0]
    if "\\" in rel_path:
        return rel_path.split("\\")[0]
    return "unknown"


def get_stem(rel_path):
    """获取文件主干名（不含路径和扩展名）"""
    name = rel_path.replace("\\", "/").split("/")[-1]
    name = name.replace(".md", "")
    return name


def classify_A(target_rel, all_items):
    """
    A类检查：同一主干名、不同 domain、非制式/示例关系。
    返回匹配的冲突项列表。
    """
    target_stem = get_stem(target_rel)
    target_domain = get_domain(target_rel)
    results = []

    for item in all_items:
        rel = item.get("rel_path", "")
        if rel == target_rel:
            continue
        stem = get_stem(rel)
        dom = get_domain(rel)

        # 主干名相同、domain不同
        if stem == target_stem and dom != target_domain:
            # 排除制式版/示例版这种版本对（属于C类或B类）
            fname = rel.replace("\\", "/").split("/")[-1]
            tname = target_rel.replace("\\", "/").split("/")[-1]
            if "制式版" in fname and "示例版" in tname:
                continue
            if "示例版" in fname and "制式版" in tname:
                continue
            results.append(rel)

    return results


def classify_B(rel_path):
    """B类检查：文件名含版本号或状态词"""
    fname = rel_path.replace("\\", "/").split("/")[-1]
    for pat in VERSION_PATTERNS:
        if re.search(pat, fname):
            return True

    # 检查版本对：制式版 vs 示例版
    if "制式版" in fname or "示例版" in fname:
        return True

    return False


def classify_C(target_rel, pair_lookup, all_items):
    """
    C类检查：与同 domain 文件 Cosine > 0.95（高语义重叠）。
    排除已归为 B 类的。
    """
    target_domain = get_domain(target_rel)
    results = []

    for item in all_items:
        rel = item.get("rel_path", "")
        if rel == target_rel:
            continue
        dom = get_domain(rel)
        if dom != target_domain:
            continue

        pair = pair_lookup.get((target_rel, rel))
        if pair and pair.get("cosine", 0) >= 0.95:
            results.append({
                "peer": rel,
                "cosine": pair["cosine"],
                "f1": pair.get("f1", 0),
            })

    return results


def check_frontmatter(rel_path):
    """读取 Frontmatter 获取 type/trust_level"""
    for fpath in APPROVED.rglob("*.md"):
        try:
            r = str(fpath.relative_to(APPROVED))
            if r == rel_path:
                text = fpath.read_text(encoding="utf-8", errors="replace")
                m = FM_RE.match(text)
                if m:
                    fm = json.loads(json.dumps(__import__('yaml').safe_load(m.group(1)) or {}))
                    return {
                        "type": fm.get("type", ""),
                        "trust_level": fm.get("trust_level", ""),
                        "title": fm.get("title", ""),
                        "relates": fm.get("relates", ""),
                        "created": fm.get("created", ""),
                        "updated": fm.get("updated", ""),
                    }
        except Exception:
            continue
    return {}


def main():
    print("[classifier] 加载冲突列表...")
    items = load_prioritization()
    print(f"[classifier] 66 个冲突项")

    print("[classifier] 加载认知拓扑图...")
    top_relations, pair_lookup = load_cognitive_map()
    print(f"[classifier] {len(top_relations)} 条关系")

    # ========== 分类 ==========
    classification = {}
    for item in items:
        rel = item.get("rel_path", "")
        if not rel:
            continue

        cat_A = classify_A(rel, items)
        cat_B = classify_B(rel)
        cat_C = classify_C(rel, pair_lookup, items)

        # 优先级：A > B > C（一条记录只能归一类）
        final_cat = "C"
        if cat_A:
            final_cat = "A"
        elif cat_B:
            final_cat = "B"

        classification[rel] = {
            "category": final_cat,
            "score": item.get("priority_score", 0),
            "doc_type": item.get("doc_type", ""),
            "hits": item.get("hit_cnt", 0),
            "conflict_type": item.get("conflict_type", ""),
            "lifecycle": item.get("lifecycle_state", ""),
            "domain": get_domain(rel),
            "A_peers": cat_A,
            "B_flag": cat_B,
            "C_peers": cat_C,
        }

    # ========== 统计 ==========
    cat_counts = {"A": 0, "B": 0, "C": 0}
    for info in classification.values():
        cat_counts[info["category"]] += 1

    print(f"\n[classifier] 分类结果:")
    print(f"  A类（同名异义）: {cat_counts['A']}")
    print(f"  B类（版本迭代）: {cat_counts['B']}")
    print(f"  C类（重复冗余）: {cat_counts['C']}")

    # ========== 输出报告 ==========
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 冲突分类报告 — WinClaw v1.5 Phase 2")
    lines.append(f"**生成时间**: {now}")
    lines.append("")
    lines.append("## 分类统计")
    lines.append(f"| 类别 | 含义 | 数量 |")
    lines.append(f"|:---:|---|---|")
    lines.append(f"| A | 同名异义（不同 domain 的同名文件） | {cat_counts['A']} |")
    lines.append(f"| B | 版本迭代（含版本号/状态词/制式示例） | {cat_counts['B']} |")
    lines.append(f"| C | 重复冗余（Cosine > 0.95 同域） | {cat_counts['C']} |")
    lines.append("")

    for cat in ["A", "B", "C"]:
        cat_items = {k: v for k, v in classification.items() if v["category"] == cat}
        if not cat_items:
            continue
        lines.append(f"## {'A' if cat == 'A' else 'B' if cat == 'B' else 'C'}类明细")
        lines.append("")
        for rel, info in sorted(cat_items.items(), key=lambda x: -x[1]["score"]):
            stem = rel.replace("\\", "/").split("/")[-1]
            lines.append(f"### {stem}")
            lines.append(f"- **路径**: `{rel}`")
            lines.append(f"- **域**: {info['domain']} | **类型**: {info['doc_type']} | **优先级**: {info['score']}")
            lines.append(f"- **命中**: {info['hits']}次 | **生命周期**: {info['lifecycle'] or '未设置'}")
            if info["A_peers"]:
                lines.append(f"- **同名文件（跨域）**:")
                for p in info["A_peers"]:
                    lines.append(f"  - `{p}`")
                lines.append(f"- **建议策略**: 留两者，重命名低频项，增加 related_to 关联")
            if info["C_peers"]:
                lines.append(f"- **重复候选（Cosine > 0.95）**:")
                for cp in info["C_peers"]:
                    lines.append(f"  - `{cp['peer']}` (Cos={cp['cosine']:.4f})")
                lines.append(f"- **建议策略**: 保留高信度者，低者归档至 _archive/")
            if info["B_flag"] or not info["A_peers"]:
                lines.append(f"- **建议策略**: 应用证据权重仲裁（保留最新/高信度，标记旧版）")
            lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.5 Phase 2 conflict_classifier · 定性层*")

    REPORTS.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS / "conflict_classification_66.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[classifier] 报告已生成: {report_path}")

    # ========== 输出 ADR 配置供 Task 2 ==========
    # A 类 → arb_mode: rename
    # B 类 → arb_mode: version
    # C 类 → arb_mode: merge
    arb_config = {}
    for rel, info in classification.items():
        mode = {"A": "rename", "B": "version", "C": "merge"}.get(info["category"], "unknown")
        arb_config[rel] = {
            "category": info["category"],
            "arb_mode": mode,
            "domain": info["domain"],
            "score": info["score"],
            "A_peers": info["A_peers"],
            "C_peers": [p["peer"] for p in info["C_peers"]],
        }

    config_path = EVAL_DIR / "conflict_classification.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump({
            "generated_at": now,
            "classification": arb_config,
            "stats": cat_counts,
        }, f, ensure_ascii=False, indent=2)
    print(f"[classifier] ADR 配置已输出: {config_path}")


if __name__ == "__main__":
    main()
