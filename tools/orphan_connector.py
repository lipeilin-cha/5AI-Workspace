#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.2 - orphan_connector.py (Lightweight Edition)
=======================================================
孤儿文档检测 + 连接推荐

核心设计：
  - 默认使用轻量级关键词/共现统计（O(N) 单次扫描）
  - 可选 --deep-scan 启用 Embedding 模型（慢但更准）
  - 输出标准化 YAML 提案，供人工审核

分类输出：
  - 确认孤儿（无入链）
  - 推荐 Top-3 连接候选（含 confidence / shared_keywords / relation_type）
  - 支持 --auto-proposal 自动生成 link_proposal YAML

用法：
  python tools/orphan_connector.py --scan
  python tools/orphan_connector.py --recommend
  python tools/orphan_connector.py --auto-proposal
  python tools/orphan_connector.py --deep-scan
  python tools/orphan_connector.py --report
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from datetime import datetime
from collections import Counter
from typing import Dict, List, Optional, Tuple

# Windows 控制台编码兼容：避免 emoji/特殊字符触发 GBK UnicodeEncodeError
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# Windows 控制台编码兼容：避免 emoji/特殊字符触发 GBK UnicodeEncodeError
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WORKSPACE = Path(os.environ.get("WINCLAW_HOME", "C:/WinClaw_Vault"))
REPORTS_DIR = WORKSPACE / "_reports" / "governance"

# 排除目录
EXCLUDE_PATTERNS = ["agents", "tools", "_备份恢复", "_reports",
                     "cross_index", ".git", "__pycache__", "node_modules"]


# ============================================================================
# 工具函数
# ============================================================================

def should_include(file_path: Path) -> bool:
    rel = str(file_path.relative_to(WORKSPACE))
    for pat in EXCLUDE_PATTERNS:
        if pat in rel:
            return False
    return True


def extract_doc_id(content: str) -> Optional[str]:
    match = re.search(r'doc_id:\s*(\S+)', content)
    return match.group(1).strip() if match else None


def get_keywords(text: str, min_len: int = 2, max_len: int = 5) -> Counter:
    """提取中文词汇（2-5 字）"""
    words = re.findall(rf'[\u4e00-\u9fa5]{{{min_len},{max_len}}}', text)
    # 过滤停用词
    stopwords = {
        "我们", "你们", "他们", "她们", "自己", "大家", "别人",
        "可以", "应该", "需要", "必须", "能够", "可能", "已经",
        "这个", "那个", "这些", "那些", "这样", "那样",
        "因为", "所以", "但是", "而且", "如果", "虽然",
        "什么", "怎么", "为什么", "哪个", "哪里",
        "时候", "地方", "方面", "问题", "情况", "事情",
        "一个", "一些", "这种", "那种", "对于", "关于",
    }
    return Counter(w for w in words if w not in stopwords and len(w) >= 2)


def get_english_keywords(text: str) -> Counter:
    """提取英文关键词"""
    words = re.findall(r'[a-zA-Z][a-zA-Z0-9_\-]{2,}', text.lower())
    stopwords = {"the", "and", "for", "are", "but", "not", "you", "all",
                "can", "with", "this", "that", "from", "have", "has",
                "was", "were", "been", "being", "will", "shall", "should"}
    return Counter(w for w in words if w not in stopwords)


# ============================================================================
# 扫描与索引
# ============================================================================

def scan_all_files() -> List[Dict]:
    """单次扫描所有文件，构建索引"""
    file_data = []
    approved_dir = WORKSPACE / "_approved"
    governance_dir = WORKSPACE / "_governance"

    for root in [approved_dir, governance_dir]:
        if not root.exists():
            continue
        for file_path in root.rglob("*.md"):
            if not should_include(file_path):
                continue
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
                words = get_keywords(content[:5000])
                eng_words = get_english_keywords(content[:5000])
                words.update(eng_words)

                file_data.append({
                    "path": file_path,
                    "rel_path": str(file_path.relative_to(WORKSPACE)),
                    "stem": file_path.stem,
                    "doc_id": extract_doc_id(content),
                    "words": words,
                    "content_sample": content[:2000],
                })
            except Exception:
                pass

    return file_data


def build_incoming_index(file_data: List[Dict]) -> Dict[str, int]:
    """构建入链索引：stem/doc_id -> 入链数"""
    incoming = Counter()
    # 先建立 stem -> 文件映射
    stem_set = set(f["stem"] for f in file_data)
    doc_id_set = set(f["doc_id"] for f in file_data if f["doc_id"])

    for f in file_data:
        content = f["content_sample"]
        # 从内容中提取出链
        links = re.findall(r'\[\[([^\]|]+)', content)
        for link in links:
            target = link.strip()
            if "#intentional-island" in target or "#island" in target:
                continue
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            # 解析目标
            target = target.split("|")[0].strip()
            target = target.split("/")[-1].strip()
            if target.endswith(".md"):
                target = target[:-3]

            if target in stem_set or target in doc_id_set:
                incoming[target] += 1

    return dict(incoming)


def find_orphans(file_data: List[Dict], incoming: Dict[str, int]) -> List[Dict]:
    """识别孤儿文档"""
    orphans = []
    for f in file_data:
        stem_incoming = incoming.get(f["stem"], 0)
        doc_id_incoming = incoming.get(f["doc_id"], 0) if f["doc_id"] else 0
        total_incoming = stem_incoming + doc_id_incoming

        if total_incoming == 0:
            orphans.append(f)
    return orphans


# ============================================================================
# 推荐算法
# ============================================================================

def recommend_lightweight(orphan: Dict, file_data: List[Dict],
                          top_k: int = 3) -> List[Dict]:
    """轻量级推荐：基于关键词共现"""
    candidates = []
    orphan_words = orphan["words"]

    if not orphan_words:
        return []

    for f in file_data:
        if f["stem"] == orphan["stem"]:
            continue

        common = set(orphan_words.keys()) & set(f["words"].keys())
        if not common:
            continue

        # 加权得分：共同词频之和
        score = sum(orphan_words[w] * f["words"][w] for w in common)
        # 归一化
        normalized = min(1.0, score / 50.0)

        if normalized > 0.15:
            candidates.append({
                "target": f["rel_path"],
                "target_stem": f["stem"],
                "confidence": round(normalized, 2),
                "shared_keywords": sorted(common, key=lambda w: -orphan_words[w])[:5],
            })

    candidates.sort(key=lambda x: x["confidence"], reverse=True)
    return candidates[:top_k]


def recommend_deep(orphan: Dict, file_data: List[Dict],
                    top_k: int = 3) -> List[Dict]:
    """深度推荐：基于 Embedding 余弦相似度"""
    try:
        from sentence_transformers import SentenceTransformer
        from sklearn.metrics.pairwise import cosine_similarity
    except ImportError:
        print("⚠️ sentence-transformers 未安装，降级为轻量级推荐", file=sys.stderr)
        return recommend_lightweight(orphan, file_data, top_k)

    print(f"  🔬 加载 Embedding 模型...", file=sys.stderr)
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    orphan_emb = model.encode(orphan["content_sample"])

    candidates = []
    for f in file_data:
        if f["stem"] == orphan["stem"]:
            continue
        try:
            emb = model.encode(f["content_sample"])
            sim = float(cosine_similarity([orphan_emb], [emb])[0][0])
            if sim > 0.3:
                common = set(orphan["words"].keys()) & set(f["words"].keys())
                candidates.append({
                    "target": f["rel_path"],
                    "target_stem": f["stem"],
                    "confidence": round(sim, 2),
                    "shared_keywords": sorted(common, key=lambda w: -orphan["words"].get(w, 0))[:5],
                })
        except Exception:
            continue

    candidates.sort(key=lambda x: x["confidence"], reverse=True)
    return candidates[:top_k]


def infer_relation_type(orphan: Dict, candidate: Dict) -> str:
    """推断关系类型"""
    keywords = candidate.get("shared_keywords", [])
    rel_keywords = {
        "引用": ["依据", "参考", "引用", "参见", "详见"],
        "补充": ["补充", "另外", "此外", "同时", "以及"],
        "对立": ["但是", "然而", "相反", "区别", "不同"],
        "包含": ["包括", "包含", "分为", "下属", "属于"],
    }

    for rel, kws in rel_keywords.items():
        if any(kw in keywords for kw in kws):
            return rel
    return "相关"


# ============================================================================
# 提案生成
# ============================================================================

def generate_proposal(orphan: Dict, candidates: List[Dict]) -> str:
    """生成 YAML 格式的 link_proposal"""
    lines = []
    lines.append(f"# Link Proposal for: {orphan['rel_path']}")
    lines.append(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"source:")
    lines.append(f"  path: {orphan['rel_path']}")
    lines.append(f"  doc_id: {orphan.get('doc_id', 'unknown')}")
    lines.append(f"candidates:")
    for i, c in enumerate(candidates, 1):
        rel_type = infer_relation_type(orphan, c)
        lines.append(f"  - rank: {i}")
        lines.append(f"    target: {c['target']}")
        lines.append(f"    confidence: {c['confidence']}")
        lines.append(f"    shared_keywords: {json.dumps(c['shared_keywords'], ensure_ascii=False)}")
        lines.append(f"    relation_type: {rel_type}")
        lines.append(f"    human_decision: pending")
    lines.append("")
    return "\n".join(lines) + "\n"


# ============================================================================
# 报告生成
# ============================================================================

def generate_report(orphans: List[Dict], recommendations: Dict[str, List[Dict]],
                    lightweight: bool) -> Path:
    """生成 Markdown 报告"""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_file = REPORTS_DIR / f"orphan_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

    lines = []
    lines.append("# 🏝️ 孤儿文档连接推荐报告")
    lines.append("")
    lines.append(f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"> 算法模式：{'Deep (Embedding)' if not lightweight else 'Lightweight (Keywords)'}")
    lines.append(f"> 孤儿文档数：**{len(orphans)}**")
    lines.append("")

    # 统计
    has_recs = sum(1 for o in orphans if recommendations.get(o["stem"]))
    lines.append(f"## 📊 摘要")
    lines.append("")
    lines.append(f"- 孤儿总数: {len(orphans)}")
    lines.append(f"- 有推荐候选: {has_recs}")
    lines.append(f"- 无推荐候选: {len(orphans) - has_recs}")
    lines.append("")

    # 详细清单
    lines.append("## 📋 孤儿文档清单")
    lines.append("")
    for orphan in orphans:
        lines.append(f"### `{orphan['rel_path']}`")
        lines.append(f"- doc_id: `{orphan.get('doc_id', '未定义')}`")
        recs = recommendations.get(orphan["stem"], [])
        if recs:
            lines.append(f"- 推荐候选 ({len(recs)}):")
            for i, r in enumerate(recs, 1):
                lines.append(f"  {i}. `{r['target']}` (confidence: {r['confidence']:.2f})")
                if r.get("shared_keywords"):
                    lines.append(f"     keywords: {', '.join(r['shared_keywords'])}")
        else:
            lines.append(f"- ⚠️ 无合适候选（建议人工处理或标记为 #intentional-island）")
        lines.append("")

    report_file.write_text("\n".join(lines), encoding="utf-8")
    return report_file


# ============================================================================
# 主入口
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.2 孤儿连接推荐")
    parser.add_argument("--scan", action="store_true", help="仅扫描孤儿文档")
    parser.add_argument("--recommend", action="store_true", help="生成连接推荐")
    parser.add_argument("--auto-proposal", action="store_true",
                        help="自动生成 link_proposal YAML 文件")
    parser.add_argument("--deep-scan", action="store_true",
                        help="启用 Embedding 深度扫描（慢但更准）")
    parser.add_argument("--report", action="store_true", help="生成 Markdown 报告")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    parser.add_argument("--min-confidence", type=float, default=0.3,
                        help="最低置信度阈值（默认 0.3）")
    parser.add_argument("--limit", type=int, default=20,
                        help="最多处理 N 个孤儿（默认 20）")
    args = parser.parse_args()

    # 默认行为：如果啥都没指定，就全跑
    if not any([args.scan, args.recommend, args.auto_proposal, args.report, args.json]):
        args.scan = True
        args.recommend = True

    print("🔍 扫描文件索引...", file=sys.stderr)
    file_data = scan_all_files()
    print(f"   索引了 {len(file_data)} 个文件", file=sys.stderr)

    incoming = build_incoming_index(file_data)
    orphans = find_orphans(file_data, incoming)
    print(f"🏝️ 发现 {len(orphans)} 个孤儿文档", file=sys.stderr)

    if args.scan and not args.recommend:
        for o in orphans[:args.limit]:
            print(f"  📄 {o['rel_path']} (doc_id: {o.get('doc_id', '?')})")
        sys.exit(0)

    # 生成推荐
    recommendations = {}
    if args.recommend or args.auto_proposal or args.report or args.json:
        algo = recommend_deep if args.deep_scan else recommend_lightweight
        algo_name = "Deep" if args.deep_scan else "Lightweight"
        print(f"🤖 使用 {algo_name} 算法生成推荐...", file=sys.stderr)

        for i, orphan in enumerate(orphans[:args.limit], 1):
            recs = algo(orphan, file_data, top_k=3)
            # 过滤低置信度
            recs = [r for r in recs if r["confidence"] >= args.min_confidence]
            recommendations[orphan["stem"]] = recs

            if args.recommend:
                print(f"\n📄 {orphan['rel_path']}")
                print(f"   doc_id: {orphan.get('doc_id', '未定义')}")
                if recs:
                    for j, r in enumerate(recs, 1):
                        print(f"   候选 {j}: {r['target']} (confidence: {r['confidence']:.2f})")
                        if r.get("shared_keywords"):
                            print(f"      keywords: {', '.join(r['shared_keywords'])}")
                else:
                    print(f"   ⚠️ 无合适候选")

    # JSON 输出
    if args.json:
        output = {
            "total_orphans": len(orphans),
            "scanned": min(len(orphans), args.limit),
            "algorithm": "deep" if args.deep_scan else "lightweight",
            "orphans": [
                {
                    "path": o["rel_path"],
                    "doc_id": o.get("doc_id"),
                    "candidates": recommendations.get(o["stem"], [])
                }
                for o in orphans[:args.limit]
            ]
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        sys.exit(0)

    # 自动生成提案文件
    if args.auto_proposal:
        proposals_dir = WORKSPACE / "_reports" / "governance" / "proposals"
        proposals_dir.mkdir(parents=True, exist_ok=True)
        count = 0
        for orphan in orphans[:args.limit]:
            recs = recommendations.get(orphan["stem"], [])
            if not recs:
                continue
            proposal = generate_proposal(orphan, recs)
            prop_file = proposals_dir / f"proposal_{orphan['stem']}.yaml"
            prop_file.write_text(proposal, encoding="utf-8")
            count += 1
        print(f"\n📄 已生成 {count} 个 link_proposal YAML 文件 → {proposals_dir}")

    # 生成报告
    if args.report:
        report_file = generate_report(orphans, recommendations,
                                      lightweight=not args.deep_scan)
        print(f"\n📄 报告已生成: {report_file}")


if __name__ == "__main__":
    main()
