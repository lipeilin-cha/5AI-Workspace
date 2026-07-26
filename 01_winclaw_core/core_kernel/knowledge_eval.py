#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
knowledge_eval.py — WinClaw v1.4 Phase 3b
RAG faithfulness 评估 + FA 熔断阈值 + 知识缺口检测 + 语义冲突零容忍

策略:
  - 黄色预警: 连续 2 个月 FA 均值 < 0.65
  - 红色熔断: 连续 3 个月 FA 均值 < 0.65 或 单月 FA < 0.40
  - 豁免: _staging/ 或 has_structural_conflict:true 文件不计入熔断统计
  - 缺口检测: FA < 0.40 自动生成 _staging/gap-*.md 补全提案
  - 零容忍: 互斥事实冲突 → _staging/CRITICAL_ 文件 + 暂停修剪/FAQ

用法:
  python knowledge_eval.py                          # 全量
  python knowledge_eval.py --quick                  # 前10题快速验证
  python knowledge_eval.py --domain contract_mgmt   # 单域
  python knowledge_eval.py --skip-alert             # 跳过熔断检查
"""

import os, re, yaml, json
from datetime import datetime
from pathlib import Path
from collections import Counter, defaultdict

# === 配置 ============================================================
APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
QUESTIONS = Path(r"C:\WinClaw_Vault\_metrics\eval\questions.yaml")
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

FA_THRESHOLD_YELLOW = 0.65   # 黄色预警
FA_THRESHOLD_RED = 0.40      # 红色熔断（单月）
TREND_WINDOW_MONTHS = 3      # 趋势窗口

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)
SENTENCE_SPLIT = re.compile(r'(?<=[。！？：；\n])')
STOP_CHARS = set('的是了与和的在我有这那什么怎么哪里为何如何是否多少哪')


# ====================================================================
#  工具函数
# ====================================================================

def _char_bigrams(text):
    chars = re.findall(r'[\u4e00-\u9fff\d]', text.lower())
    return {chars[i] + chars[i+1] for i in range(len(chars)-1)} if len(chars) >= 2 else set(chars)


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "eval_dryrun.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def _load_previous_scores():
    """读取最近一次 eval_raw_*.json 的 FA 数据，用于趋势判断"""
    files = sorted(OUTPUT_DIR.glob("eval_raw_*.json"))
    if not files:
        return []
    latest = files[-1]
    try:
        with open(latest, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [r.get("faithfulness_avg", 0) for r in data]
    except Exception:
        return []


def _load_conflict_file_list():
    """构建 has_structural_conflict:true 的文件集"""
    conflict_set = set()
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            if m:
                fm = yaml.safe_load(m.group(1)) or {}
                if fm.get("has_structural_conflict") is True:
                    conflict_set.add(str(fpath))
        except Exception:
            continue
    return conflict_set


def _is_exempt_file(filepath, conflict_set):
    path_str = str(filepath)
    if "_staging" in path_str or STAGING in Path(path_str).parents:
        return True
    return filepath in conflict_set


# ====================================================================
#  核心评测
# ====================================================================

def load_questions(path=QUESTIONS):
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, list) else []


def load_knowledge_index():
    index = []
    conflict_set = _load_conflict_file_list()
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            body = text[m.end():].strip() if m else text.strip()
            fm = yaml.safe_load(m.group(1)) if m else {}
            rel = fpath.relative_to(APPROVED)
            is_exempt = _is_exempt_file(str(fpath), conflict_set)
            index.append({
                "path": str(fpath),
                "text": body,
                "name": fpath.stem,
                "title": fm.get("title", ""),
                "type": fm.get("type", ""),
                "domain": rel.parts[0],
                "is_exempt": is_exempt,
            })
        except Exception:
            continue
    return index


def retrieve_context(question, index, top_k=5):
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
    question = q_item["question"]
    key_claims = q_item.get("key_claims", [])
    domain = q_item.get("domain", "unknown")
    contexts = retrieve_context(question, index, top_k=5)
    ctx_texts = [c["text"] for c in contexts]
    ctx_exempt = all(c.get("is_exempt", False) for c in contexts)

    gold_scores = []
    for kc in key_claims:
        score = check_claim_faithfulness(kc, ctx_texts)
        gold_scores.append(score)
    avg_gold = sum(gold_scores) / len(gold_scores) if gold_scores else 0.0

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
        "context_all_exempt": ctx_exempt,
        "claim_details": [
            {"claim": kc, "score": round(s, 3)}
            for kc, s in zip(key_claims, gold_scores)
        ],
        "gen_details": [
            {"claim": c, "score": round(s, 3)}
            for c, s in zip(answer_claims, gen_scores)
        ],
    }


# ====================================================================
#  熔断检测（Phase 3b）
# ====================================================================

def check_alert_status(results, previous_means=None):
    """检查 FA 熔断状态。返回 (status, message, details_dict)"""
    exempt_ids = set()
    non_exempt_scores = []
    for r in results:
        if r.get("context_all_exempt", False):
            exempt_ids.add(r["id"])
        else:
            non_exempt_scores.append(r["faithfulness_avg"])

    if not non_exempt_scores:
        return "OK", "所有题目均被豁免", {"exempt_count": len(exempt_ids), "eval_count": 0}

    current_mean = sum(non_exempt_scores) / len(non_exempt_scores)

    # 单月红色熔断
    if current_mean < FA_THRESHOLD_RED:
        return "CRITICAL", (
            f"红色熔断：当前 FA 均值 {current_mean:.4f} < {FA_THRESHOLD_RED}"
        ), {
            "current_mean": round(current_mean, 4),
            "threshold": FA_THRESHOLD_RED,
            "reason": "single_month_below_red",
            "non_exempt_count": len(non_exempt_scores),
            "exempt_count": len(exempt_ids),
        }

    # 趋势熔断
    if previous_means:
        all_means = previous_means + [current_mean]
        recent = all_means[-TREND_WINDOW_MONTHS:]

        if len(recent) >= TREND_WINDOW_MONTHS:
            consecutive_below = sum(1 for m in recent if m < FA_THRESHOLD_YELLOW)
            if consecutive_below >= TREND_WINDOW_MONTHS:
                return "RED", (
                    f"趋势熔断：连续 {TREND_WINDOW_MONTHS} 个月 FA < {FA_THRESHOLD_YELLOW}"
                    f" (最近: {', '.join(f'{m:.4f}' for m in recent)})"
                ), {
                    "current_mean": round(current_mean, 4),
                    "recent_means": [round(m, 4) for m in recent],
                    "threshold": FA_THRESHOLD_YELLOW,
                    "reason": "trend_3mo_below_yellow",
                }

            if consecutive_below >= 2:
                return "YELLOW", (
                    f"黄色预警：连续 2 个月 FA < {FA_THRESHOLD_YELLOW}"
                    f" (最近: {', '.join(f'{m:.4f}' for m in recent[-2:])})"
                ), {
                    "current_mean": round(current_mean, 4),
                    "recent_means": [round(m, 4) for m in recent],
                    "threshold": FA_THRESHOLD_YELLOW,
                    "reason": "trend_2mo_below_yellow",
                }

    return "OK", (
        f"FA 均值 {current_mean:.4f} >= {FA_THRESHOLD_YELLOW}，状态正常"
    ), {
        "current_mean": round(current_mean, 4),
        "threshold": FA_THRESHOLD_YELLOW,
        "non_exempt_count": len(non_exempt_scores),
        "exempt_count": len(exempt_ids),
    }


# ====================================================================
#  知识缺口检测（Phase 3b）
# ====================================================================

def detect_knowledge_gaps(results):
    """检测 FA < 0.40 的问题，标记为知识缺口"""
    gaps = []
    for r in results:
        if r["faithfulness_avg"] < FA_THRESHOLD_RED and not r.get("context_all_exempt", False):
            gaps.append(r)
    return gaps


def generate_gap_proposal(gap_result):
    """为单个知识缺口生成 .md 提案文件"""
    now = datetime.now().strftime("%Y-%m-%d")
    safe_name = re.sub(r'[^\w]', '_', gap_result["id"])
    filename = f"gap-{safe_name}-{now}.md"
    path = STAGING / filename

    content = f"""---
id: gap-{gap_result['id']}-{now}
type: gap_proposal
status: draft
domain: {gap_result['domain']}
created: {now}
tags: [knowledge_gap, auto_detected]
---

# 知识缺口提案: {gap_result['id']}

## 缺口信息

- **问题**: {gap_result['question']}
- **域**: {gap_result['domain']}
- **FA 分数**: {gap_result['faithfulness_avg']:.4f}
- **检测时间**: {now}
- **检测方式**: 自动（Phase 3b FA 阈值检测）

## 问题描述

评测问题 "{gap_result['question']}" 的 Faithfulness 分数低于红色阈值
({FA_THRESHOLD_RED})，表明当前知识库中缺乏足够的信息来可靠地回答该问题。

## 当前检索到的上下文

"""
    for name in gap_result.get("context_names", [])[:3]:
        content += f"- {name}\n"

    content += f"""
## 补全要求

请在下方填写缺失的知识内容：

### 缺失知识摘要

*<!-- 请描述缺失的知识内容 -->*

### 建议来源

*<!-- 如: XX合同模板第X条、XX管理办法、XX制度 -->*

### 建议文件位置

*<!-- 如: _approved/contract_mgmt/01_基础库/ -->*

### 优先级评估

- [ ] P0 - 立即补全
- [ ] P1 - 本周内
- [ ] P2 - 本月内

---
*自动生成于 {now} | WinClaw v1.4 Phase 3b knowledge_gap_detection*
"""
    path.write_text(content, encoding="utf-8")
    return filename


# ====================================================================
#  语义冲突零容忍（Phase 3b）
# ====================================================================

def _check_existing_semantic_conflicts():
    """
    检查 external semantic_conflict_detector.py 是否已生成冲突报告。
    如果存在高确信度的语义矛盾（Jaccard > 0.3 且 score_gap > 5），
    返回冲突文件列表；否则返回空列表。
    """
    metrics_eval = Path(r"C:\WinClaw_Vault\_metrics\eval")
    files = sorted(metrics_eval.glob("semantic_conflict_raw_*.json"))
    if not files:
        return []

    try:
        with open(files[-1], "r", encoding="utf-8") as f:
            data = json.load(f)

        # 只提取高确信度语义矛盾（已有专用检测器认定）
        high_conflict_pairs = []
        for pair in data:
            if pair.get("conflict_label") == "潜在冲突" and pair.get("jaccard_similarity", 0) > 0.3:
                high_conflict_pairs.append(pair)
        return high_conflict_pairs
    except Exception:
        return []


def generate_critical_conflict_alert(conflicts):
    """生成关键语义冲突告警文件"""
    if not conflicts:
        return None

    now_ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    filename = f"CRITICAL_SEMANTIC_CONFLICT_{now_ts}.md"
    path = STAGING / filename

    lines = []
    lines.append("# 关键语义冲突告警")
    lines.append(f"**检测时间**: {now_ts}")
    lines.append(f"**冲突数**: {len(conflicts)}")
    lines.append("")

    lines.append("| # | 文档A | 文档B | Jaccard | 分数差 |")
    lines.append("|:---:|:---|:---|:---:|:---:|")
    for i, c in enumerate(conflicts, 1):
        lines.append(f"| {i} | {c.get('doc_a_title', c.get('doc_a', '?'))[:40]} | {c.get('doc_b_title', c.get('doc_b', '?'))[:40]} | {c.get('jaccard_similarity', 0):.3f} | {c.get('score_gap', 0):.1f} |")
    lines.append("")

    lines.append("## 自动响应")
    lines.append("- 语义冲突风险已标记")
    lines.append("- 后续自动修剪已暂停")
    lines.append("- FAQ 入库已暂停")
    lines.append("- 请人工审阅后通过 ADR 解决")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return filename


# ====================================================================
#  报告生成
# ====================================================================

def generate_report(results, alert_status=None, alert_msg="", alert_details=None, gaps=None):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    scores_avg = [r["faithfulness_avg"] for r in results]

    lines = []
    lines.append("# 知识库 Faithfulness 评测报告")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**模式**: {'熔断已激活' if alert_status else '空运行'}")
    lines.append("")

    if alert_status:
        icons = {"OK": "OK", "YELLOW": "YELLOW", "RED": "RED", "CRITICAL": "CRITICAL"}
        lines.append("## 熔断状态")
        lines.append(f"**状态**: {icons.get(alert_status, '?')} {alert_status}")
        lines.append(f"**消息**: {alert_msg}")
        if alert_details:
            lines.append(f"**详情**: {json.dumps(alert_details, ensure_ascii=False)}")
        lines.append("")

    if gaps:
        lines.append(f"## 知识缺口 ({len(gaps)} 个)")
        for g in gaps:
            lines.append(f"- **{g['id']}** [{g['domain']}] FA={g['faithfulness_avg']:.4f}: {g['question'][:60]}")
        lines.append("")
        lines.append("缺口提案已生成至 `_staging/gap-*.md`。")
        lines.append("")

    lines.append("## 一、总体摘要")
    lines.append(f"| 指标 | 值 |")
    lines.append(f"|:---|:---:|")
    lines.append(f"| 评测问题数 | {len(results)} |")
    if scores_avg:
        lines.append(f"| FA 均值 | {sum(scores_avg)/len(scores_avg):.4f} |")
        lines.append(f"| FA 中位数 | {sorted(scores_avg)[len(scores_avg)//2]:.4f} |")
    lines.append("")

    lines.append("## 二、分数分布")
    buckets = {"0.0-0.2": 0, "0.2-0.4": 0, "0.4-0.6": 0, "0.6-0.8": 0, "0.8-1.0": 0}
    for s in scores_avg:
        if s < 0.2: buckets["0.0-0.2"] += 1
        elif s < 0.4: buckets["0.2-0.4"] += 1
        elif s < 0.6: buckets["0.4-0.6"] += 1
        elif s < 0.8: buckets["0.6-0.8"] += 1
        else: buckets["0.8-1.0"] += 1
    lines.append("| 区间 | 数量 | 占比 |")
    for bucket, count in buckets.items():
        pct = count / len(results) * 100 if results else 0
        lines.append(f"| {bucket} | {count} | {pct:.1f}% |")
    lines.append("")

    lines.append("## 三、按域分布")
    domain_scores = defaultdict(list)
    for r in results:
        domain_scores[r["domain"]].append(r["faithfulness_avg"])
    lines.append("| 域 | 题数 | 均值 | 最低 |")
    for d, sl in sorted(domain_scores.items()):
        lines.append(f"| {d} | {len(sl)} | {sum(sl)/len(sl):.4f} | {min(sl):.4f} |")
    lines.append("")

    lines.append("## 四、低分清单 (FA < 0.6)")
    low_scorers = sorted([r for r in results if r["faithfulness_avg"] < 0.6], key=lambda x: x["faithfulness_avg"])
    for r in low_scorers:
        lines.append(f"- **{r['id']}** ({r['domain']}) FA={r['faithfulness_avg']:.4f}: {r['question'][:50]}")
    lines.append("")

    lines.append("## 五、逐题明细")
    lines.append("| 题号 | 域 | FA | 主张数 |")
    for r in results:
        lines.append(f"| {r['id']} | {r['domain']} | {r['faithfulness_avg']:.4f} | {r['claim_count']} |")
    lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.4 Phase 3b knowledge_eval*")
    return "\n".join(lines)


# ====================================================================
#  Main
# ====================================================================

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--domain")
    parser.add_argument("--skip-alert", action="store_true")
    args = parser.parse_args()

    print("[knowledge_eval] 加载评测集...")
    questions = load_questions()
    log_result("INIT", f"加载 {len(questions)} 个问题")

    if args.domain:
        questions = [q for q in questions if q.get("domain") == args.domain]
        log_result("INIT", f"过滤域 {args.domain}: {len(questions)} 题")
    if args.quick:
        questions = questions[:10]
        log_result("INIT", "快速模式")

    print("[knowledge_eval] 加载知识库索引...")
    index = load_knowledge_index()
    log_result("INIT", f"索引 {len(index)} 个文件")

    print(f"[knowledge_eval] 评测 {len(questions)} 个问题...")
    results = []
    for i, q in enumerate(questions):
        result = evaluate_question(q, index)
        results.append(result)
        pct = round((i + 1) / len(questions) * 100)
        log_result("EVAL", f"{q['id']}: FA={result['faithfulness_avg']:.4f}")

    alert_status = alert_msg = alert_details = None
    gaps = []
    semantic_conflicts = []

    if not args.skip_alert:
        prior_scores = _load_previous_scores()
        alert_status, alert_msg, alert_details = check_alert_status(results, prior_scores)
        log_result("ALERT", f"{alert_status}: {alert_msg}")

        gaps = detect_knowledge_gaps(results)
        if gaps:
            log_result("GAP", f"检测到 {len(gaps)} 个知识缺口")
            for g in gaps:
                fname = generate_gap_proposal(g)
                log_result("GAP_PROPOSAL", f"已生成: {fname}")

        semantic_conflicts = _check_existing_semantic_conflicts()
        if semantic_conflicts:
            fname = generate_critical_conflict_alert(semantic_conflicts)
            log_result("SEMANTIC_CONFLICT", f"检测到 {len(semantic_conflicts)} 对高确信度语义矛盾")
            flag_path = STAGING / ".semantic_conflict_lock"
            flag_path.write_text(f"semantic_conflict_detected: {len(semantic_conflicts)}\ntime: {datetime.now().isoformat()}\n", encoding="utf-8")
            log_result("LOCK", "自动修剪和 FAQ 入库已暂停（语义冲突锁）")
        else:
            log_result("SEMANTIC_CONFLICT", "无语义冲突（未检测到高确信度矛盾）")

        report = generate_report(results, alert_status, alert_msg, alert_details, gaps)
    else:
        report = generate_report(results)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = OUTPUT_DIR / f"report_dryrun_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"报告: {report_path}")

    json_path = OUTPUT_DIR / f"eval_raw_{ts}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    log_result("DONE", f"JSON: {json_path}")

    scores = [r["faithfulness_avg"] for r in results]
    print(f"\n[knowledge_eval] OK")
    print(f"  均值: {sum(scores)/len(scores):.4f}")
    print(f"  中位数: {sorted(scores)[len(scores)//2]:.4f}")
    print(f"  熔断: {alert_status if not args.skip_alert else 'skip'}")
    print(f"  缺口: {len(gaps)}")
    print(f"  语义冲突: {len(semantic_conflicts)}")


if __name__ == "__main__":
    main()
