#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cognitive_mapper.py — WinClaw v1.5 认知映射器
替代 relation_miner.py（已备份为 relation_miner_legacy.py）

核心升级（vs relation_miner v1.4 Jaccard 词集法）：
1. 字符级 n-gram TF-IDF 向量化（捕捉语义深层关联）
2. 余弦相似度（替代 Jaccard 纯词重叠）
3. F1 评分过滤（Precision/Recall 双阈值 0.7）
4. GraphML 知识拓扑图输出（networkx）
5. 保留 legacy 脚本做 A/B 对比

用法:
  python cognitive_mapper.py                          # 全域映射
  python cognitive_mapper.py --domain contract_mgmt    # 单域试点
  python cognitive_mapper.py --threshold 0.6           # F1 阈值（默认 0.7）
  python cognitive_mapper.py --compare                 # 与 legacy 做 A/B 对比
"""

import os, re, yaml, json, math
from datetime import datetime
from pathlib import Path
from collections import defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx

# === 配置 ===
APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
WIKI_MAPS = Path(r"C:\WinClaw_Vault\wiki\maps")
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)

# 评估阈值
F1_THRESHOLD = 0.7       # 强关联 F1 阈值
WEAK_F1_THRESHOLD = 0.4  # 弱关联 F1 下限（0.4 ≤ F1 < 0.7 为弱关联）
MIN_SIMILARITY = 0.1     # 最低余弦相似度
TOP_K_PER_DOC = 5        # 每文档最多保留的边（强关联+弱关联合计）
TOP_K_STRONG = 5         # 强关联上限
TOP_K_WEAK = 3            # 弱关联上限（每文档）


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "cognitive_mapper.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def parse_fm(fpath):
    try:
        text = fpath.read_text(encoding="utf-8", errors="replace")
        m = FM_RE.match(text)
        if not m:
            return {}, text
        return yaml.safe_load(m.group(1)) or {}, text
    except Exception:
        return {}, ""


def get_domain(fpath):
    try:
        parts = fpath.relative_to(APPROVED).parts
        return parts[0] if parts else "unknown"
    except ValueError:
        return "outside"


def clean_text(text):
    """清洗文本：去除 frontmatter、markdown 符号"""
    text = FM_RE.sub('', text)
    text = re.sub(r'[#\*\->\[\]\(\)\|\:\uff0c\u3002\u3001\uff1a\uff1b\uff01\uff1f'
                  r'\u201c\u201d\u2018\u2019\u300c\u300d\u300a\u300b\u2014\u2026\u00b7]',
                  '', text)
    return text.strip()


def load_documents(domain_filter=None):
    """加载文档，返回 (ids, texts, metas) 三元组"""
    ids = []
    texts = []
    metas = []
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        if domain_filter:
            dom = get_domain(fpath)
            if dom != domain_filter:
                continue

        fm, raw_text = parse_fm(fpath)
        body = clean_text(raw_text)
        if len(body) < 20:
            continue

        rel_path = str(fpath.relative_to(APPROVED))
        ids.append(rel_path)
        texts.append(body)
        metas.append({
            "path": str(fpath),
            "rel_path": rel_path,
            "domain": get_domain(fpath),
            "title": fm.get("title", ""),
            "type": fm.get("type", ""),
            "trust_level": fm.get("trust_level", "L1"),
            "tags": fm.get("tags", []),
            "has_conflict": bool(fm.get("has_structural_conflict", False)),
            "size": int(fpath.stat().st_size),
        })

    return ids, texts, metas


def to_native(v):
    """将 numpy 类型转为原生 Python 类型"""
    if hasattr(v, 'item'):
        return v.item()
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    return v


def compute_embeddings(texts):
    """
    用 sklearn TfidfVectorizer 做字符级 n-gram 向量化。
    ngram_range=(2,3) 捕捉中文语义组合，TF-IDF 加权抑制高频泛词。
    """
    vectorizer = TfidfVectorizer(
        analyzer='char',
        ngram_range=(2, 3),
        min_df=1,
        max_df=0.85,
        sublinear_tf=True,
        dtype=np.float32,
    )
    matrix = vectorizer.fit_transform(texts)
    vocab_size = len(vectorizer.vocabulary_)
    return matrix, vectorizer, vocab_size


def compute_f1_from_vector(vec_a_idx, vec_b_idx, matrix):
    """
    从 TF-IDF 向量计算 Precision/Recall/F1。
    文档A 视为查询，文档B 视为文档。
    """
    row_a = matrix[vec_a_idx].toarray().flatten()
    row_b = matrix[vec_b_idx].toarray().flatten()

    nz_a = row_a.nonzero()[0]
    nz_b = row_b.nonzero()[0]

    if len(nz_a) == 0 or len(nz_b) == 0:
        return 0.0, 0.0, 0.0

    common = np.intersect1d(nz_a, nz_b)
    if len(common) == 0:
        return 0.0, 0.0, 0.0

    sum_common = row_a[common].sum()
    sum_a = row_a[nz_a].sum()
    sum_b = row_b[nz_b].sum()

    precision = float(sum_common / sum_a) if sum_a > 0 else 0.0
    recall = float(sum_common / sum_b) if sum_b > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    return precision, recall, f1


def build_knowledge_graph(ids, metas, matrix, strong_threshold=F1_THRESHOLD):
    """构建知识拓扑图——分层写入。
    
    - F1 >= strong_threshold → 强关联，strength='strong'
    - WEAK_F1_THRESHOLD <= F1 < strong_threshold → 弱关联，strength='weak'
    - F1 < WEAK_F1_THRESHOLD → 过滤
    """
    G = nx.Graph()
    n = len(ids)
    weak_threshold = WEAK_F1_THRESHOLD

    # 加节点
    for i, doc_id in enumerate(ids):
        m = metas[i]
        G.add_node(doc_id,
                   domain=m["domain"],
                   doctype=m["type"],
                   title=m["title"][:60],
                   trust_level=m["trust_level"],
                   has_conflict=str(m["has_conflict"]),
                   size=int(m["size"]),
                   )

    # 余弦相似度矩阵
    sim_matrix = cosine_similarity(matrix)

    edge_count_strong = 0
    edge_count_weak = 0

    for i in range(n):
        strong_scores = []
        weak_scores = []
        for j in range(n):
            if i == j:
                continue
            cos_sim = float(sim_matrix[i][j])
            if cos_sim < MIN_SIMILARITY:
                continue
            prec, rec, f1 = compute_f1_from_vector(i, j, matrix)
            if f1 >= strong_threshold:
                strong_scores.append((cos_sim, f1, prec, rec, j))
            elif f1 >= weak_threshold:
                weak_scores.append((cos_sim, f1, prec, rec, j))

        # 强关联（排序后取 TOP_K_STRONG）
        strong_scores.sort(key=lambda x: (-x[0], -x[1]))
        for cos_sim, f1, prec, rec, j in strong_scores[:TOP_K_STRONG]:
            G.add_edge(ids[i], ids[j],
                       cosine_similarity=round(cos_sim, 4),
                       f1=round(f1, 4),
                       precision=round(prec, 4),
                       recall=round(rec, 4),
                       strength="strong",
                       )
            edge_count_strong += 1

        # 弱关联（排序后取 TOP_K_WEAK）
        weak_scores.sort(key=lambda x: (-x[0], -x[1]))
        for cos_sim, f1, prec, rec, j in weak_scores[:TOP_K_WEAK]:
            # 避免重复边（同一对已有强边则跳过弱边）
            if G.has_edge(ids[i], ids[j]):
                continue
            G.add_edge(ids[i], ids[j],
                       cosine_similarity=round(cos_sim, 4),
                       f1=round(f1, 4),
                       precision=round(prec, 4),
                       recall=round(rec, 4),
                       strength="weak",
                       )
            edge_count_weak += 1

    return G, edge_count_strong + edge_count_weak, edge_count_strong, edge_count_weak


def write_graphml(G, path):
    """输出 GraphML 拓扑图"""
    path.parent.mkdir(parents=True, exist_ok=True)
    nx.write_graphml(G, str(path), encoding='utf-8')


def write_json_report(G, ids, metas, path):
    """输出 JSON 拓扑报告（所有值已转原生 Python 类型）"""
    data = {
        "nodes": len(G.nodes),
        "edges": len(G.edges),
        "domains": {},
        "top_relations": [],
    }

    # 按域统计
    for doc_id in ids:
        m = metas[ids.index(doc_id)]
        dom = m["domain"]
        if dom not in data["domains"]:
            data["domains"][dom] = {"files": 0, "relations": 0}
        data["domains"][dom]["files"] += 1

    for u, v, attr in G.edges(data=True):
        dom_u = G.nodes[u]["domain"]
        if dom_u in data["domains"]:
            data["domains"][dom_u]["relations"] += 1

        data["top_relations"].append({
            "source": u,
            "target": v,
            "cosine": to_native(attr.get("cosine_similarity", 0)),
            "f1": to_native(attr.get("f1", 0)),
            "precision": to_native(attr.get("precision", 0)),
            "recall": to_native(attr.get("recall", 0)),
        })

    data["top_relations"].sort(key=lambda x: -x["f1"])

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def legacy_compare(ids, texts, metas):
    """
    与 legacy relation_miner 的 Jaccard 方法做 A/B 对比。
    """
    STOP_WORDS = {"的", "了", "与", "和", "及", "或", "在", "是", "有", "为",
                  "以", "之", "不", "从", "到", "于", "这", "那", "其", "中",
                  "制式版", "示例版", "合同", "模板", "附件"}

    def jaccard_tokens(a, b):
        tokens_a = set(re.split(r'[_\-\s（(）)/]+', Path(a).stem)) - STOP_WORDS
        tokens_b = set(re.split(r'[_\-\s（(）)/]+', Path(b).stem)) - STOP_WORDS
        if not tokens_a or not tokens_b:
            return 0.0
        return float(len(tokens_a & tokens_b) / len(tokens_a | tokens_b))

    old_results = []
    for i, doc_a in enumerate(ids):
        for j, doc_b in enumerate(ids):
            if i >= j:
                continue
            jac = jaccard_tokens(doc_a, doc_b)
            if jac > 0.0:
                old_results.append((doc_a, doc_b, jac))

    matrix, _, _ = compute_embeddings(texts)
    new_results = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            cos = float(cosine_similarity(matrix[i:i+1], matrix[j:j+1])[0][0])
            if cos >= MIN_SIMILARITY:
                prec, rec, f1 = compute_f1_from_vector(i, j, matrix)
                new_results.append((ids[i], ids[j], cos, f1))

    old_count = len(old_results)
    new_count = len(new_results)
    old_avg = sum(r[2] for r in old_results) / old_count if old_count else 0
    new_avg = sum(r[3] for r in new_results) / new_count if new_count else 0
    old_pos_new_pos = sum(
        1 for a, b, _ in old_results
        if any(a == x[0] and b == x[1] for x in new_results)
    )

    report_lines = [
        "## A/B 对比：认知映射器 vs Legacy Jaccard",
        "",
        f"| 指标 | Legacy (Jaccard) | v1.5 (TF-IDF+Cosine) |",
        f"|:---|:---:|:---:|",
        f"| 检测关联数 | {old_count} | {new_count} |",
        f"| 平均分 | {old_avg:.4f} | {new_avg:.4f} |",
        f"| 交叉确认 | - | {old_pos_new_pos} |",
        "",
        "新算法优势：",
        "- TF-IDF 字符 n-gram 能捕捉语义组合（如「信用评价」和「信用评级」共享大量 2/3-gram）",
        "- Cosine 相似度比 Jaccard 词集更精细，TF-IDF 加权抑制停用词噪声",
        "- F1 双阈值过滤（默认 0.7）自动排除低质量关联",
    ]

    return "\n".join(report_lines), old_count, new_count, old_avg, new_avg


def generate_report(G, ids, metas, edge_count, threshold,
                    old_count=None, new_count=None, old_avg=None, new_avg=None):
    """生成综合报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# 认知映射器报告 — WinClaw v1.5 Cognitive Mapper",
        f"**生成时间**: {now}",
        "",
        "## 概览",
        f"| 指标 | 值 |",
        f"|:---|:---:|",
        f"| 文档数 | {len(ids)} |",
        f"| 关系边数 | {edge_count} |",
        f"| F1 阈值 | {threshold} |",
    ]
    if len(ids) > 1:
        density = edge_count / (len(ids) * (len(ids) - 1) / 2)
        lines.append(f"| 拓扑密度 | {density:.4f} |")
    lines.append("")

    if old_count is not None:
        lines += [
            "## A/B 对比",
            f"| 算法 | 检测关联数 | 平均分 |",
            f"|:---|:---:|:---:|",
            f"| Legacy Jaccard | {old_count} | {old_avg:.4f} |",
            f"| v1.5 TF-IDF+Cosine | {new_count} | {new_avg:.4f} |",
            "",
        ]

    # 按域分布
    lines.append("## 按域分析")
    domain_stats = defaultdict(lambda: {"docs": 0, "edges": 0})
    for doc_id in ids:
        dom = G.nodes[doc_id]["domain"]
        domain_stats[dom]["docs"] += 1
    for u, v in G.edges():
        dom = G.nodes[u]["domain"]
        domain_stats[dom]["edges"] += 1
    lines.append("| 域 | 文档数 | 关系数 |")
    for dom, s in sorted(domain_stats.items()):
        lines.append(f"| {dom} | {s['docs']} | {s['edges']} |")
    lines.append("")

    # Top 关系
    lines.append("## Top-20 强关联关系")
    lines.append("| # | 源文件 | 目标文件 | Cosine | F1 |")
    top_edges = sorted(G.edges(data=True),
                       key=lambda x: -x[2].get('cosine_similarity', 0))[:20]
    for i, (u, v, attr) in enumerate(top_edges, 1):
        src = Path(u).stem[:35]
        tgt = Path(v).stem[:35]
        cos = attr.get('cosine_similarity', 0)
        f1 = attr.get('f1', 0)
        lines.append(f"| {i} | {src} | {tgt} | {cos:.4f} | {f1:.4f} |")
    lines.append("")

    lines += [
        "## 产出文件",
        "- **拓扑图**: `wiki/maps/knowledge_topology.graphml`",
        "- **JSON 报告**: `_metrics/eval/cognitive_map_*.json`",
        "",
        "---",
        "*WinClaw v1.5 cognitive_mapper · 认知映射器*",
    ]
    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.5 认知映射器")
    parser.add_argument("--domain", help="单域试点（如 contract_mgmt）")
    parser.add_argument("--threshold", type=float, default=F1_THRESHOLD,
                        help=f"F1 阈值（默认 {F1_THRESHOLD}）")
    parser.add_argument("--compare", action="store_true",
                        help="与 legacy 做 A/B 对比")
    args = parser.parse_args()

    domain_info = f" (域: {args.domain})" if args.domain else ""
    print(f"[cognitive_mapper] 加载文档{domain_info}...")
    ids, texts, metas = load_documents(domain_filter=args.domain)
    log_result("LOAD", f"{len(ids)} 个文档")

    print("[cognitive_mapper] 计算 TF-IDF 字符 n-gram Embedding...")
    matrix, vectorizer, vocab_size = compute_embeddings(texts)

    feature_names = vectorizer.get_feature_names_out()
    ngram_sums = np.array(matrix.sum(axis=0)).flatten()
    top_idx = ngram_sums.argsort()[-20:][::-1]
    print(f"  Top-20 特征 n-gram: {[str(feature_names[i]) for i in top_idx]}")
    log_result("VECTORIZE", f"词汇量: {vocab_size}, 矩阵: {matrix.shape}")

    compare_report = ""
    old_c = new_c = old_a = new_a = None
    if args.compare:
        print("[cognitive_mapper] 执行 A/B 对比...")
        compare_report, old_c, new_c, old_a, new_a = legacy_compare(ids, texts, metas)
        log_result("COMPARE", f"Legacy: {old_c} 关联 | v1.5: {new_c} 关联")

    print(f"[cognitive_mapper] 构建知识拓扑图 (F1阈值={args.threshold})...")
    G, edge_count_total, edge_count_strong, edge_count_weak = build_knowledge_graph(
        ids, metas, matrix, strong_threshold=args.threshold
    )
    log_result("GRAPH", f"{len(G.nodes)} 节点, {edge_count_total} 边 (强={edge_count_strong}, 弱={edge_count_weak})")

    # GraphML 输出
    graphml_path = WIKI_MAPS / "knowledge_topology.graphml"
    write_graphml(G, graphml_path)
    log_result("WRITE_GRAPHML", str(graphml_path))

    # JSON 报告
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = OUTPUT_DIR / f"cognitive_map_{ts}.json"
    write_json_report(G, ids, metas, json_path)
    log_result("WRITE_JSON", str(json_path))

    # Markdown 报告
    report = generate_report(G, ids, metas, edge_count_total, args.threshold,
                             old_c, new_c, old_a, new_a)
    if compare_report:
        report += "\n\n" + compare_report
    report_path = OUTPUT_DIR / f"cognitive_report_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("WRITE_REPORT", str(report_path))

    print(f"\n[cognitive_mapper] OK")
    print(f"  文档: {len(ids)} -> 词汇量: {vocab_size}")
    print(f"  图: {len(G.nodes)} 节点, {edge_count_total} 边 (强={edge_count_strong}, 弱={edge_count_weak})")
    print(f"  拓扑: {graphml_path}")
    if args.compare:
        print(f"  Legacy Jaccard: {old_c} 条 | v1.5 Cosine+F1: {new_c} 条")


if __name__ == "__main__":
    main()
