#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
semantic_conflict_detector.py — WinClaw v1.4 Phase 3a Step 4
语义冲突检测：找出针对同一主题给出矛盾回答的文档对。

方法：
1. 从评测集问题出发，检索每题的 top-k 文档
2. 对检索到同一道题的多篇文档，用 2-gram overlap 检测内容相似度
3. 高相似度 + 高分数差距的文档对 → 潜在冲突（语义重叠但结论不一致）
4. 输出冲突报告

空运行模式：只读，不修改任何文件。

用法:
  python semantic_conflict_detector.py              # 全量
  python semantic_conflict_detector.py --quick      # 快速（前10题）
"""

import os, re, yaml, json
from datetime import datetime
from pathlib import Path
from collections import defaultdict

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
QUESTIONS = Path(r"C:\WinClaw_Vault\_metrics\eval\questions.yaml")
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)
STOP_CHARS = set('的是了与和的在我有这那什么怎么哪里为何如何是否多少哪')


def _char_bigrams(text):
    chars = re.findall(r'[\u4e00-\u9fff\d]', text.lower())
    return {chars[i] + chars[i+1] for i in range(len(chars)-1)} if len(chars) >= 2 else set()


def load_questions(path=QUESTIONS, nq=None):
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data[:nq] if isinstance(data, list) and nq else (data if isinstance(data, list) else [])


def load_knowledge_index():
    index = []
    for fpath in sorted(APPROVED.rglob("*.md")):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            body = text[m.end():].strip() if m else text.strip()
            fm = yaml.safe_load(m.group(1)) if m else {}
            rel = fpath.relative_to(APPROVED)
            index.append({
                "path": str(fpath),
                "text": body,
                "name": fpath.stem,
                "title": fm.get("title", ""),
                "type": fm.get("type", ""),
                "domain": rel.parts[0],
                "rel_path": str(rel),
            })
        except Exception:
            continue
    return index


def retrieve(question, index, top_k=5):
    """检索，返回 (entry, raw_score) 列表"""
    q_chars = set()
    for ch in question.strip():
        if '\u4e00' <= ch <= '\u9fff' and ch not in STOP_CHARS:
            q_chars.add(ch)
    q_nums = set(re.findall(r'\d+', question))

    scored = []
    for entry in index:
        text = entry["text"].lower()
        name = entry["name"].lower()
        if not q_chars:
            continue
        char_hits = sum(1 for ch in q_chars if ch in text)
        if char_hits == 0:
            continue
        char_recall = char_hits / len(q_chars)
        name_hits = sum(1 for ch in q_chars if ch in name)
        num_hits = sum(1 for n in q_nums if n in text)
        score = char_recall * 10 + name_hits * 0.5 + num_hits * 2
        scored.append((score, entry))

    scored.sort(key=lambda x: (-x[0], x[1]['name']))
    return scored[:top_k]


def detect_semantic_conflicts(questions, index):
    """检测语义冲突文档对"""
    # 对每道题，找到同时被检索到的一组文档，检测它们之间的语义重叠
    conflict_pairs = []  # [(doc_a, doc_b, overlap, question_info)]
    question_doc_map = defaultdict(lambda: defaultdict(list))  # qid -> rel_path -> scores

    for q in questions:
        qid = q["id"]
        retrieved = retrieve(q["question"], index)
        for score, entry in retrieved:
            question_doc_map[qid][entry["rel_path"]].append(score)

    # 对每道题，两两比较同时出现的文档
    seen_pairs = set()
    for qid, doc_dict in question_doc_map.items():
        doc_paths = list(doc_dict.keys())
        for i in range(len(doc_paths)):
            for j in range(i + 1, len(doc_paths)):
                pa, pb = doc_paths[i], doc_paths[j]
                pair_key = tuple(sorted([pa, pb]))

                # 找这对文档的内容
                entry_a = next((e for e in index if e["rel_path"] == pa), None)
                entry_b = next((e for e in index if e["rel_path"] == pb), None)
                if not entry_a or not entry_b:
                    continue

                # 计算内容重叠（2-gram）
                bg_a = _char_bigrams(entry_a["text"])
                bg_b = _char_bigrams(entry_b["text"])
                if not bg_a or not bg_b:
                    continue
                overlap = len(bg_a & bg_b)
                jaccard = overlap / len(bg_a | bg_b) if (bg_a | bg_b) else 0

                # 计算分数差距
                scores_a = doc_dict[pa]
                scores_b = doc_dict[pb]
                max_a = max(scores_a)
                max_b = max(scores_b)
                gap = abs(max_a - max_b)

                # 判定是否为潜在冲突：
                # 条件1：内容有一定重叠（jaccard > 0.15）
                # 条件2：排名差距大（一个高排名一个低排名 = 可能给出不同答案）
                if jaccard >= 0.15:
                    label = "重叠" if gap < 3 else "潜在冲突"
                    conflict_pairs.append({
                        "qid": qid,
                        "doc_a": pa,
                        "doc_a_domain": entry_a["domain"],
                        "doc_a_title": entry_a["title"] or entry_a["name"],
                        "doc_b": pb,
                        "doc_b_domain": entry_b["domain"],
                        "doc_b_title": entry_b["title"] or entry_b["name"],
                        "jaccard_similarity": round(jaccard, 4),
                        "score_gap": round(gap, 2),
                        "max_score_a": round(max_a, 2),
                        "max_score_b": round(max_b, 2),
                        "conflict_label": label,
                    })
                    seen_pairs.add(pair_key)

    conflict_pairs.sort(key=lambda x: -x["jaccard_similarity"])
    return conflict_pairs


def generate_report(conflicts, questions):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("# 语义冲突检测报告（Semantic Conflict Detection）")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**评测问题数**: {len(questions)}")
    lines.append(f"**检测到文档对**: {len(conflicts)}")
    lines.append("")

    # 统计
    label_counts = defaultdict(int)
    for c in conflicts:
        label_counts[c["conflict_label"]] += 1
    lines.append("| 分类 | 数量 |")
    lines.append("|:---|---:|")
    lines.append(f"| 潜在冲突 | {label_counts.get('潜在冲突', 0)} |")
    lines.append(f"| 重叠（无冲突） | {label_counts.get('重叠', 0)} |")
    lines.append("")

    # 冲突列表
    real_conflicts = [c for c in conflicts if c["conflict_label"] == "潜在冲突"]
    if real_conflicts:
        lines.append(f"## 一、潜在冲突文档对（{len(real_conflicts)} 对）")
        lines.append("| 问题 | 文档A | 域 | 文档B | 域 | Jaccard | 分数差 |")
        lines.append("|:---|:---|:---:|:---|:---:|:---:|:---:|")
        for c in real_conflicts[:30]:
            lines.append(f"| {c['qid']} | {c['doc_a_title'][:30]} | {c['doc_a_domain']} | {c['doc_b_title'][:30]} | {c['doc_b_domain']} | {c['jaccard_similarity']:.3f} | {c['score_gap']:.1f} |")
        lines.append("")

    # 高重叠列表
    high_overlap = [c for c in conflicts if c["jaccard_similarity"] > 0.3]
    if high_overlap:
        lines.append(f"## 二、高重叠文档对（Jaccard > 0.3, {len(high_overlap)} 对）")
        lines.append("这些文档内容高度相似，建议检查是否需要合并或去重。")
        lines.append("| 文档A | 文档B | Jaccard | 分数差 |")
        lines.append("|:---|:---|:---:|:---:|")
        for c in sorted(high_overlap, key=lambda x: -x["jaccard_similarity"])[:20]:
            lines.append(f"| {c['doc_a_title'][:30]} | {c['doc_b_title'][:30]} | {c['jaccard_similarity']:.3f} | {c['score_gap']:.1f} |")
        lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.4 Phase 3a semantic_conflict_detector · 空运行模式*")
    return "\n".join(lines)


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "conflict_detection.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--min-jaccard", type=float, default=0.12, help="最小Jaccard阈值")
    args = parser.parse_args()

    print("[conflict] 加载评测集...")
    questions = load_questions(nq=10 if args.quick else None)
    log_result("INIT", f"{len(questions)} 个问题")

    print("[conflict] 加载知识库索引...")
    index = load_knowledge_index()
    log_result("INIT", f"{len(index)} 个文件")

    print("[conflict] 冲突检测...")
    conflicts = detect_semantic_conflicts(questions, index)
    log_result("DONE", f"发现 {len(conflicts)} 个文档对")

    report = generate_report(conflicts, questions)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = OUTPUT_DIR / f"semantic_conflict_report_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"报告: {report_path}")

    json_path = OUTPUT_DIR / f"semantic_conflict_raw_{ts}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(conflicts, f, ensure_ascii=False, indent=2)
    log_result("DONE", f"JSON: {json_path}")

    real_conflicts = [c for c in conflicts if c["conflict_label"] == "潜在冲突"]
    print(f"\n[conflict] ✅ 完成")
    print(f"  总文档对: {len(conflicts)}")
    print(f"  潜在冲突: {len(real_conflicts)}")
    print(f"  高重叠(J>0.3): {sum(1 for c in conflicts if c['jaccard_similarity'] > 0.3)}")


if __name__ == "__main__":
    main()
