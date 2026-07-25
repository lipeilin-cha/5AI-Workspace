#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conflict_prioritization.py — WinClaw v1.4 Phase 3a Step 5
冲突优先级排序：整合多源冲突信号，排定修复先后顺序。

输入：
  1. structural_conflict report（已有 55 冲突→66 文件标记）
  2. semantic_conflict report（Step 4 产出）
  3. contribution scores（Step 3 产出，用得越多的文档优先级越高）
  4. health_check data（生命周期/过期/置信度衰减）

输出：按优先级排序的冲突修复列表。

用法:
  python conflict_prioritization.py                          # 全量
  python conflict_prioritization.py --quick                  # 快速（前10问题）
"""

import os, re, yaml, json
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
METRICS_DIR = Path(r"C:\WinClaw_Vault\_metrics")
CONFLICTS_DIR = METRICS_DIR / "conflicts"
EVAL_DIR = METRICS_DIR / "eval"
OUTPUT_DIR = EVAL_DIR
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")
QUESTIONS = EVAL_DIR / "questions.yaml"

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)
STOP_CHARS = set('的是了与和的在我有这那什么怎么哪里为何如何是否多少哪')


def load_frontmatter_index():
    """读取所有文件的 Frontmatter"""
    fm_index = {}
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            if m:
                fm = yaml.safe_load(m.group(1)) or {}
                rel = str(fpath.relative_to(APPROVED))
                fm_index[rel] = dict(fm)
                fm_index[rel]["_path"] = str(fpath)
                fm_index[rel]["_rel"] = rel
        except Exception:
            continue
    return fm_index


def load_structural_conflicts(fm_index):
    """从 Frontmatter 中读取已有冲突标记"""
    conflicts = []
    for rel, fm in fm_index.items():
        if fm.get("has_structural_conflict") is True:
            conflicts.append({
                "rel_path": rel,
                "type": "structural",
                "desc": fm.get("title", "") or rel,
            })
        # 通用 has_conflict 字段
        if fm.get("has_conflict") is True:
            conflicts.append({
                "rel_path": rel,
                "type": "general",
                "desc": fm.get("title", "") or rel,
            })
    return conflicts


def load_semantic_conflicts():
    """读取语义冲突报告（JSON）"""
    pattern = "semantic_conflict_raw_*.json"
    files = sorted(EVAL_DIR.glob(pattern))
    if not files:
        return []
    latest = files[-1]
    with open(latest, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


def load_contribution_scores():
    """读取贡献度评分（JSON）"""
    pattern = "contribution_raw_*.json"
    files = sorted(EVAL_DIR.glob(pattern))
    if not files:
        return {}
    latest = files[-1]
    with open(latest, "r", encoding="utf-8") as f:
        data = json.load(f)
    # 转为 {rel_path: {"hits": X, "weighted_sum": Y}}
    result = {}
    for entry in data:
        result[entry.get("rel_path", "")] = {
            "hits": entry.get("hits", 0),
            "weighted_sum": entry.get("weighted_sum", 0),
            "dominance": entry.get("dominance", 0),
        }
    return result


def compute_priority(conflict_files, fm_index, contrib, semantic_pairs):
    """计算每个冲突文件/冲突对的优先级分数"""
    prioritization = []

    # === 从语义冲突对中提取文件 ===
    semantic_file_scores = defaultdict(float)
    for pair in semantic_pairs:
        if pair.get("score_gap", 0) > 3 and pair.get("jaccard_similarity", 0) > 0.15:
            for doc_key in ["doc_a", "doc_b"]:
                rel = pair.get(doc_key, "")
                semantic_file_scores[rel] += pair.get("jaccard_similarity", 0) * pair.get("score_gap", 0)

    # === 对每个结构冲突文件评分 ===
    for cf in conflict_files:
        rel = cf["rel_path"]
        fm = fm_index.get(rel, {})
        base_score = 10  # 基础分

        # 1. 贡献度加分（用得越多越紧急）
        contrib_info = contrib.get(rel, {})
        hits = contrib_info.get("hits", 0)
        weighted = contrib_info.get("weighted_sum", 0)
        contrib_factor = min(hits * 5 + weighted, 50)
        base_score += contrib_factor

        # 2. 语义冲突加分
        semantic_bonus = semantic_file_scores.get(rel, 0)
        base_score += min(semantic_bonus * 2, 30)

        # 3. 文档类型加权
        doc_type = fm.get("type", "")
        type_weight = {"sop": 10, "rule": 10, "template": 8, "entity": 7, "faq": 5, "case": 6, "regulation": 9}
        base_score += type_weight.get(doc_type, 5)

        # 4. 过期惩罚（如果有 expiry_date）
        expiry = fm.get("expiry_date", "")
        if expiry:
            try:
                exp_date = datetime.strptime(expiry, "%Y-%m-%d")
                if exp_date < datetime.now():
                    base_score += 15  # 已过期 → 高优先级
                elif exp_date < datetime.now() + timedelta(days=30):
                    base_score += 8  # 即将过期
            except ValueError:
                pass

        # 5. 生命周期状态
        lc = fm.get("lifecycle_state", "")
        if lc in ["draft", "needs_review"]:
            base_score += 5

        base_score += cf.get("score_bonus", 0)

        prioritization.append({
            "rel_path": rel,
            "title": cf.get("desc", rel),
            "conflict_type": cf["type"],
            "priority_score": round(base_score, 1),
            "hit_cnt": hits,
            "weighted_sum": weighted,
            "doc_type": doc_type,
            "lifecycle_state": lc,
        })

    # 按优先级降序排列
    prioritization.sort(key=lambda x: -x["priority_score"])
    return prioritization


def generate_report(prioritized, conflicts, semantic_pairs, contrib, total_files=462):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 冲突优先级排序报告")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**知识库文件数**: {total_files}")
    lines.append(f"**结构冲突文件数**: {len(conflicts)}")
    lines.append(f"**语义冲突文档对**: {len(semantic_pairs)}")
    lines.append(f"**已排序项目**: {len(prioritized)}")
    lines.append("")

    # 排序摘要
    lines.append("## 一、优先级排序（降序）")
    lines.append("| # | 文件 | 类型 | 得分 | 命中 | 类型 | 生命周期 |")
    lines.append("|:---:|:---|:---:|:---:|:---:|:---:|:---:|")
    for i, p in enumerate(prioritized[:50], 1):
        lines.append(f"| {i} | {p['rel_path']} | {p['conflict_type']} | {p['priority_score']:.1f} | {p['hit_cnt']} | {p['doc_type']} | {p['lifecycle_state']} |")
    lines.append("")

    # 按类型分组
    lines.append("## 二、按冲突类型分组")
    type_stats = defaultdict(lambda: {"count": 0, "avg_score": 0.0, "total_score": 0.0})
    for p in prioritized:
        ts = type_stats[p["conflict_type"]]
        ts["count"] += 1
        ts["total_score"] += p["priority_score"]
    for t, s in type_stats.items():
        s["avg_score"] = round(s["total_score"] / s["count"], 1)
    lines.append("| 类型 | 数量 | 平均优先级 |")
    lines.append("|:---|:---:|:---:|")
    for t, s in sorted(type_stats.items()):
        lines.append(f"| {t} | {s['count']} | {s['avg_score']} |")
    lines.append("")

    # 修复建议按批次
    lines.append("## 三、修复批次建议")
    if prioritized:
        p50 = sorted([p["priority_score"] for p in prioritized])
        if len(p50) >= 3:
            p33 = p50[len(p50)//3]
            p66 = p50[2*len(p50)//3]
        else:
            p33, p66 = 15, 10

        for batch_label, threshold in [("P0 - 立即修复", 999), ("P1 - 高优先级", p66), ("P2 - 中优先级", p33)]:
            batch = [p for p in prioritized if p["priority_score"] >= threshold]
            if batch_label == "P0 - 立即修复":
                batch = [p for p in prioritized if p["priority_score"] >= 30]
            lines.append(f"### {batch_label}（{len(batch)} 项）")
            for p in batch[:10]:
                lines.append(f"- {p['rel_path']} (得分: {p['priority_score']:.1f}, 冲突: {p['conflict_type']})")
            if len(batch) > 10:
                lines.append(f"  ... 共 {len(batch)} 项")
            lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.4 Phase 3a conflict_prioritization · 空运行模式*")
    return "\n".join(lines)


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "prioritization.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()

    print("[prioritization] 加载 Frontmatter 索引...")
    fm_index = load_frontmatter_index()
    log_result("INIT", f"{len(fm_index)} 个文件")

    print("[prioritization] 加载结构冲突标记...")
    conflicts = load_structural_conflicts(fm_index)
    log_result("INIT", f"结构冲突: {len(conflicts)} 个文件")

    print("[prioritization] 加载语义冲突数据...")
    semantic_pairs = load_semantic_conflicts()
    log_result("INIT", f"语义冲突对: {len(semantic_pairs)}")

    print("[prioritization] 加载贡献度评分...")
    contrib = load_contribution_scores()
    log_result("INIT", f"贡献度文件: {len(contrib)}")

    if args.quick:
        conflicts = conflicts[:5]

    print("[prioritization] 计算优先级...")
    prioritized = compute_priority(conflicts, fm_index, contrib, semantic_pairs)
    log_result("DONE", f"排序 {len(prioritized)} 项")

    report = generate_report(prioritized, conflicts, semantic_pairs, contrib)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = OUTPUT_DIR / f"prioritization_report_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"报告: {report_path}")

    json_path = OUTPUT_DIR / f"prioritization_raw_{ts}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(prioritized, f, ensure_ascii=False, indent=2)
    log_result("DONE", f"JSON: {json_path}")

    if prioritized:
        print(f"\n[prioritization] ✅ 完成")
        print(f"  最高分: {prioritized[0]['rel_path']} ({prioritized[0]['priority_score']:.1f})")
        top_score = prioritized[0]['priority_score']
        p0 = [p for p in prioritized if p['priority_score'] >= 30]
        print(f"  P0(≥30): {len(p0)} 项")
        print(f"  总数: {len(prioritized)}")


if __name__ == "__main__":
    main()
