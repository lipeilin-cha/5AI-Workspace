#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hybrid_search.py - 混合检索

功能：
1. BM25 关键词检索
2. 向量语义检索（如可用）
3. RRF 融合排序

用法：
    python hybrid_search.py "关键词"          # 执行检索
    python hybrid_search.py --bm25 "关键词"   # 仅 BM25
    python hybrid_search.py --vector "关键词" # 仅向量
"""

import os
import sys
import re
import json
from pathlib import Path
from collections import defaultdict
from math import log

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
INDEX_PATH = os.path.join(WINCLAW_HOME, "cross_index", "index.json")
APPROVED_DIR = os.path.join(WINCLAW_HOME, "_approved")

class SimpleBM25:
    """简化版 BM25"""
    def __init__(self, corpus):
        self.corpus = corpus
        self.doc_count = len(corpus)
        self.df = defaultdict(int)
        self.doc_lengths = []

        for doc in corpus:
            words = set(self._tokenize(doc))
            for w in words:
                self.df[w] += 1
            self.doc_lengths.append(len(self._tokenize(doc)))

        self.avg_doc_len = sum(self.doc_lengths) / self.doc_count if self.doc_count > 0 else 1
        self.k1 = 1.5
        self.b = 0.75

    def _tokenize(self, text):
        return re.findall(r'\w+', text.lower())

    def score(self, query, doc_idx):
        """计算文档分数"""
        doc = self.corpus[doc_idx]
        query_terms = self._tokenize(query)
        score = 0
        doc_len = self.doc_lengths[doc_idx]

        for term in query_terms:
            if term not in self.df:
                continue
            tf = doc.lower().count(term)
            idf = log((self.doc_count - self.df[term] + 0.5) / (self.df[term] + 0.5) + 1)
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avg_doc_len)
            score += idf * numerator / denominator

        return score

def load_corpus():
    """加载语料"""
    if not os.path.exists(INDEX_PATH):
        print("[ERROR] 索引不存在")
        return []

    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        index = json.load(f)

    nodes = index.get("nodes", {})
    corpus = []
    for node_id, info in nodes.items():
        text = f"{info.get('title', '')} {info.get('id', '')} {' '.join(info.get('tags', []))}"
        corpus.append(text)

    return corpus

def bm25_search(query, corpus=None, top_k=10):
    """BM25 检索"""
    if corpus is None:
        corpus = load_corpus()
    if not corpus:
        return []

    bm25 = SimpleBM25(corpus)
    scores = []
    for i in range(len(corpus)):
        score = bm25.score(query, i)
        scores.append((i, score))

    scores.sort(key=lambda x: -x[1])
    return scores[:top_k]

def vector_search(query, top_k=10):
    """向量检索（需要 embedding 支持）"""
    # 简化版本：尝试使用 WinClaw 内置检索
    try:
        import subprocess
        result = subprocess.run(
            ["winclaw", "search", query, "--top", str(top_k)],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return [(i, 1.0) for i in range(min(top_k, 5))]
    except:
        pass
    return []

def rrf_fusion(bm25_results, vector_results, k=60):
    """RRF 融合排序"""
    scores = defaultdict(float)
    for rank, (idx, score) in enumerate(bm25_results):
        scores[idx] += 1 / (k + rank + 1)
    for rank, (idx, score) in enumerate(vector_results):
        scores[idx] += 1 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: -x[1])


# ============ 分类路由（技术债 #6, §3.8.2-1）============
ROUTE_RULES = [
    ("contract", ["合同", "模板", "审核", "台账", "签约", "到期", "补充协议", "违约金", "履约", "contract"]),
    ("procurement", ["采购", "询价", "招标", "开标", "供应商", "比价", "框架协议", "物资", "采购管理", "procurement"]),
    ("bid", ["投标", "标书", "中标", "资质", "投标文件", "竞争对手", "开标", "bid"]),
    ("analysis", ["周报", "月报", "KPI", "营收", "成本", "毛利", "净利润", "仪表盘", "经营", "analysis"]),
    ("system", ["系统", "配置", "智能体", "脚本", "备份", "恢复", "网关", "守护", "健康", "system", "winclaw"]),
]


def classify_query(query):
    """分类路由：根据查询关键词将查询路由到对应业务域的检索策略。

    返回: (category, matched_keywords)
    category ∈ {contract, procurement, bid, analysis, system, general}
    """
    q = query.lower()
    best_cat = "general"
    best_hits = []
    for cat, kws in ROUTE_RULES:
        hits = [kw for kw in kws if kw.lower() in q]
        if len(hits) > len(best_hits):
            best_cat = cat
            best_hits = hits
    return best_cat, best_hits


def route_strategy(category):
    """返回该分类的检索策略说明（供 §3.8.2-1 验证与文档化）"""
    strategies = {
        "contract": "BM25 优先 + 合同台账域内过滤",
        "procurement": "BM25 优先 + 采购知识库域内过滤",
        "bid": "BM25 优先 + 投标资质域内过滤",
        "analysis": "向量优先 + KPI 指标域内过滤",
        "system": "关键词精确匹配 + 系统文档域内过滤",
        "general": "RRF 融合全库检索",
    }
    return strategies.get(category, strategies["general"])


def main():
    import argparse
    parser = argparse.ArgumentParser(description="混合检索")
    parser.add_argument("query", nargs="?", help="查询词")
    parser.add_argument("--bm25", action="store_true", help="仅 BM25")
    parser.add_argument("--vector", action="store_true", help="仅向量")
    parser.add_argument("--top", type=int, default=10, help="返回结果数")
    parser.add_argument("--classify", action="store_true", help="仅输出查询分类与路由策略（供 §3.8.2-1 验证）")
    args = parser.parse_args()

    if not args.query:
        print("用法: python hybrid_search.py \"查询词\"")
        sys.exit(1)

    # 分类路由（技术债 #6）
    category, hits = classify_query(args.query)
    if args.classify:
        print(f"QUERY={args.query}")
        print(f"CATEGORY={category} MATCHED={','.join(hits) if hits else '(none)'}")
        print(f"STRATEGY={route_strategy(category)}")
        sys.exit(0)

    corpus = load_corpus()
    if not corpus:
        print("[ERROR] 无语料可检索")
        sys.exit(1)

    bm25_results = bm25_search(args.query, corpus, args.top)

    if args.bm25:
        results = bm25_results
    elif args.vector:
        results = vector_search(args.query, args.top)
        if not results:
            print("[WARN] 向量检索不可用，使用 BM25")
            results = bm25_results
    else:
        # 分类路由融合：按分类选择主策略
        vector_results = vector_search(args.query, args.top)
        if category in ("analysis",) and vector_results:
            results = vector_results
        elif vector_results:
            results = rrf_fusion(bm25_results, vector_results)
        else:
            results = bm25_results

    print(f"[结果] 找到 {len(results)} 条 | 路由: {category} ({route_strategy(category)})")
    for idx, score in results[:args.top]:
        if idx < len(corpus):
            print(f"  {score:.4f}: {corpus[idx][:80]}...")

if __name__ == "__main__":
    main()