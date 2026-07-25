#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
knowledge_eval.py — WinClaw v1.4 Phase 3a 空运评测
RAG faithfulness 评估：读取评测集 → 检索知识库 → 生成答案
→ 拆分原子主张 → 匹配上下文 → 计算 Faithfulness 分数。

空运行模式：仅输出报告，不触发任何权限锁定/拦截。

用法:
  python knowledge_eval.py                          # 全量评测（50题）
  python knowledge_eval.py --quick                  # 快速模式（前10题验证）
  python knowledge_eval.py --domain contract_mgmt    # 单域评测
"""

import os, re, yaml, json
from datetime import datetime
from pathlib import Path
from collections import Counter

# === 配置 ===
APPROVED = Path(r"C:\WinClaw_Vault\_approved")
QUESTIONS = Path(r"C:\WinClaw_Vault\_metrics\eval\questions.yaml")
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)

# 中文分句（基于标点）
SENTENCE_SPLIT = re.compile(r'(?<=[。！？：；\n])')

# 疑问过滤词
STOP_CHARS = set('的是了与和的在我有这那什么怎么哪里为何如何是否多少哪')


def _char_bigrams(text):
    """提取字符级2-gram（适合中文无分词场景）"""
    chars = re.findall(r'[\u4e00-\u9fff\d]', text.lower())
    return {chars[i] + chars[i+1] for i in range(len(chars)-1)} if len(chars) >= 2 else set(chars)


def load_questions(path=QUESTIONS):
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, list) else []


def load_knowledge_index():
    """构建 {path, text, type, fm} 索引"""
    index = []
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            body = text[m.end():].strip() if m else text.strip()
            fm = yaml.safe_load(m.group(1)) if m else {}
            index.append({
                "path": str(fpath),
                "text": body,
                "name": fpath.stem,
                "title": fm.get("title", ""),
                "type": fm.get("type", ""),
                "domain": fpath.relative_to(APPROVED).parts[0] if len(fpath.relative_to(APPROVED).parts) > 0 else "",
            })
        except Exception:
            continue
    return index


def retrieve_context(question, index, top_k=5):
    """关键词检索：基于单字符命中率 + 文件名加分 + 数字命中"""
    q_chars = set()
    for ch in question.strip():
        if '\u4e00' <= ch <= '\u9fff' and ch not in STOP_CHARS:
            q_chars.add(ch)
    q_nums = set(re.findall(r'\d+', question))

    scored = []
    for entry in index:
        text = entry["text"].lower()
        name = entry["name"].lower()
        title = entry["title"].lower()

        if not q_chars:
            continue

        char_hits = sum(1 for ch in q_chars if ch in text)
        if char_hits == 0:
            continue

        char_recall = char_hits / len(q_chars)
        name_hits = sum(1 for ch in q_chars if ch in name or ch in title)
        num_hits = sum(1 for n in q_nums if n in text)

        score = char_recall * 10 + name_hits * 0.5 + num_hits * 2
        scored.append((score, entry))

    scored.sort(key=lambda x: (-x[0], x[1]['name']))
    return [s[1] for s in scored[:top_k]]


def extract_claims(text):
    """将文本拆分为原子主张（基于句子分割）"""
    raw_sentences = SENTENCE_SPLIT.split(text)
    claims = []
    for s in raw_sentences:
        s = s.strip()
        if len(s) < 8:
            continue
        if re.match(r'^[\s\d\-\*\#\|\:\，\。\、\（\）\u2500-\u257f]+$', s):
            continue
        claims.append(s)
    return claims


def check_claim_faithfulness(claim, context_texts):
    """检查单个主张是否被上下文支持（基于字符级2-gram）"""
    claim_bg = _char_bigrams(claim)
    if not claim_bg:
        return 0.0

    best_score = 0.0
    for ctx in context_texts:
        ctx_bg = _char_bigrams(ctx)
        if not ctx_bg:
            continue
        overlap = len(claim_bg & ctx_bg)
        precision = overlap / len(claim_bg)
        recall = overlap / max(len(claim_bg), 1)
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        best_score = max(best_score, f1)
    return best_score


def generate_answer_from_context(question, contexts):
    """从检索到的上下文生成答案"""
    lines = []
    for ctx in contexts:
        paras = ctx["text"].split("\n")
        q_chars = set()
        for ch in question.strip():
            if '\u4e00' <= ch <= '\u9fff' and ch not in STOP_CHARS:
                q_chars.add(ch)
        best_paras = []
        for p in paras:
            p = p.strip()
            if len(p) < 10:
                continue
            hits = sum(1 for ch in q_chars if ch in p.lower())
            if hits >= max(3, len(q_chars) * 0.3):
                best_paras.append(p)
        if best_paras:
            lines.extend(best_paras[:3])
    return "\n".join(lines) if lines else ""


def evaluate_question(q_item, index):
    """评测单个问题"""
    question = q_item["question"]
    key_claims = q_item.get("key_claims", [])
    domain = q_item.get("domain", "unknown")

    contexts = retrieve_context(question, index, top_k=5)
    ctx_texts = [c["text"] for c in contexts]

    # gold key_claims 为主要评测基准
    gold_scores = []
    for kc in key_claims:
        score = check_claim_faithfulness(kc, ctx_texts)
        gold_scores.append(score)

    avg_gold = sum(gold_scores) / len(gold_scores) if gold_scores else 0.0

    # 生成答案一致性（辅助）
    answer = generate_answer_from_context(question, contexts)
    answer_claims = extract_claims(answer)
    gen_scores = []
    for claim in answer_claims:
        score = check_claim_faithfulness(claim, ctx_texts)
        gen_scores.append(score)
    avg_gen = sum(gen_scores) / len(gen_scores) if gen_scores else 0.0

    return {
        "id": q_item["id"],
        "domain": domain,
        "question": question,
        "context_count": len(contexts),
        "context_names": [c["name"] for c in contexts],
        "claim_count": len(gold_scores),
        "faithfulness_avg": round(avg_gold, 4),
        "faithfulness_recall": round(avg_gen, 4),
        "claim_details": [
            {"claim": kc, "score": round(s, 3)}
            for kc, s in zip(key_claims, gold_scores)
        ],
        "gen_details": [
            {"claim": c, "score": round(s, 3)}
            for c, s in zip(answer_claims, gen_scores)
        ],
    }


def generate_report(results):
    """生成完整评测报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    scores_avg = [r["faithfulness_avg"] for r in results]
    scores_recall = [r["faithfulness_recall"] for r in results]

    lines = []
    lines.append("# 知识库 Faithfulness 空运评测报告")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**模式**: 空运行（只读，不锁定）")
    lines.append("")

    # === 总体摘要 ===
    lines.append("## 一、总体摘要")
    lines.append(f"| 指标 | 值 |")
    lines.append(f"|:---|:---:|")
    lines.append(f"| 评测问题数 | {len(results)} |")
    if scores_avg:
        lines.append(f"| FA 均值（Gold Faithfulness）| {sum(scores_avg)/len(scores_avg):.4f} |")
        lines.append(f"| FA 中位数 | {sorted(scores_avg)[len(scores_avg)//2]:.4f} |")
        lines.append(f"| FA 最小值 | {min(scores_avg):.4f} |")
        lines.append(f"| FA 最大值 | {max(scores_avg):.4f} |")
    if scores_recall:
        lines.append(f"| Recall 均值（生成答案一致性）| {sum(scores_recall)/len(scores_recall):.4f} |")
    lines.append("")

    # 四分位数
    if scores_avg:
        sorted_s = sorted(scores_avg)
        n = len(sorted_s)
        lines.append("| 四分位数 | 值 |")
        lines.append(f"| Q1 (25%) | {sorted_s[n//4]:.4f} |")
        lines.append(f"| Q2 (50%) | {sorted_s[n//2]:.4f} |")
        lines.append(f"| Q3 (75%) | {sorted_s[3*n//4]:.4f} |")
    lines.append("")

    # === 分数分布 ===
    lines.append("## 二、分数分布")
    buckets = {"0.0-0.2": 0, "0.2-0.4": 0, "0.4-0.6": 0, "0.6-0.8": 0, "0.8-1.0": 0}
    for s in scores_avg:
        if s < 0.2: buckets["0.0-0.2"] += 1
        elif s < 0.4: buckets["0.2-0.4"] += 1
        elif s < 0.6: buckets["0.4-0.6"] += 1
        elif s < 0.8: buckets["0.6-0.8"] += 1
        else: buckets["0.8-1.0"] += 1

    lines.append(f"| 区间 | 数量 | 占比 |")
    lines.append(f"|:---|:---:|:---:|")
    for bucket, count in buckets.items():
        pct = count / len(results) * 100 if results else 0
        bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
        lines.append(f"| {bucket} | {count} | {pct:.1f}% {bar} |")
    lines.append("")

    # === 域分布 ===
    lines.append("## 三、按域分布")
    domain_scores = {}
    for r in results:
        d = r["domain"]
        if d not in domain_scores:
            domain_scores[d] = []
        domain_scores[d].append(r["faithfulness_avg"])

    lines.append(f"| 域 | 题数 | 均值 | 最低 |")
    lines.append(f"|:---|:---:|:---:|:---:|")
    for d, s_list in sorted(domain_scores.items()):
        lines.append(f"| {d} | {len(s_list)} | {sum(s_list)/len(s_list):.4f} | {min(s_list):.4f} |")
    lines.append("")

    # === 低分问题（<0.6） ===
    lines.append("## 四、低分问题清单（FA < 0.6）")
    low_scorers = [r for r in results if r["faithfulness_avg"] < 0.6]
    if low_scorers:
        low_scorers.sort(key=lambda x: x["faithfulness_avg"])
        for r in low_scorers:
            lines.append(f"### {r['id']} [{r['domain']}] FA={r['faithfulness_avg']:.4f}")
            lines.append(f"- 问题: {r['question']}")
            lines.append(f"- 检索文档: {', '.join(r['context_names'][:3])}")
            lines.append(f"- 召回分数: {r['faithfulness_recall']:.4f}")
            if r["claim_details"]:
                worst = min(r["claim_details"], key=lambda x: x["score"])
                lines.append(f"- 最低分主张: '{worst['claim'][:60]}...' ({worst['score']:.3f})")
            lines.append("")
    else:
        lines.append("（无低分问题）")
    lines.append("")

    # === 按题明细 ===
    lines.append("## 五、逐题明细")
    lines.append("| 题号 | 域 | FA | Recall | 主张数 |")
    lines.append("|:---|:---|:---:|:---:|:---:|")
    for r in results:
        lines.append(f"| {r['id']} | {r['domain']} | {r['faithfulness_avg']:.4f} | {r['faithfulness_recall']:.4f} | {r['claim_count']} |")
    lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.4 Phase 3a knowledge_eval · 空运行模式*")
    lines.append("")

    return "\n".join(lines)


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "eval_dryrun.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.4 Faithfulness 空运评测")
    parser.add_argument("--quick", action="store_true", help="快速模式（前10题）")
    parser.add_argument("--domain", help="限定域（如 contract_mgmt）")
    args = parser.parse_args()

    print("[knowledge_eval] 加载评测集...")
    questions = load_questions()
    log_result("INIT", f"加载 {len(questions)} 个评测问题")

    if args.domain:
        questions = [q for q in questions if q.get("domain") == args.domain]
        log_result("INIT", f"过滤域 {args.domain}: {len(questions)} 题")

    if args.quick:
        questions = questions[:10]
        log_result("INIT", "快速模式：前10题")

    print("[knowledge_eval] 加载知识库索引...")
    index = load_knowledge_index()
    log_result("INIT", f"索引 {len(index)} 个文件")

    print(f"[knowledge_eval] 评测 {len(questions)} 个问题...")
    results = []
    for i, q in enumerate(questions):
        result = evaluate_question(q, index)
        results.append(result)
        pct = round((i + 1) / len(questions) * 100)
        print(f"  [{pct:3d}%] {q['id']}: FA={result['faithfulness_avg']:.4f} / Recall={result['faithfulness_recall']:.4f}")
        log_result("EVAL", f"{q['id']}: FA={result['faithfulness_avg']:.4f}")

    # 生成报告
    report = generate_report(results)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = OUTPUT_DIR / f"report_dryrun_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"报告已保存: {report_path}")

    # JSON 原始数据
    json_path = OUTPUT_DIR / f"eval_raw_{ts}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    log_result("DONE", f"原始数据: {json_path}")

    # 摘要
    scores = [r["faithfulness_avg"] for r in results]
    if scores:
        low_count = sum(1 for s in scores if s < 0.6)
        print(f"\n[knowledge_eval] ✅ 完成")
        print(f"  均值: {sum(scores)/len(scores):.4f}")
        print(f"  中位数: {sorted(scores)[len(scores)//2]:.4f}")
        print(f"  最低分: {min(scores):.4f}")
        print(f"  低分(<0.6): {low_count}/{len(scores)}")


if __name__ == "__main__":
    main()
