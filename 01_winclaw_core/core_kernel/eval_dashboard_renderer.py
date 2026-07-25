#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eval_dashboard_renderer.py — WinClaw v1.4 Phase 3a Step 6
评测仪表盘渲染器：汇总 Phase 3a 全部 6 步输出为一张综合仪表盘。

聚合数据源：
  - Step 1: questions.yaml 结构元信息
  - Step 2: faithfulness 报告
  - Step 3: contribution 报告
  - Step 4: semantic conflict 报告
  - Step 5: prioritization 报告
  - 外部: health_check, dashboard_latest（v1.4 Phase 1）

输出：
  - outputs/health/eval_dashboard_{ts}.md — 聚合仪表盘
  - outputs/health/eval_dashboard_latest.md — 最新版软链接式覆盖

用法:
  python eval_dashboard_renderer.py
"""

import os, re, yaml, json
from datetime import datetime
from pathlib import Path
from collections import defaultdict

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
METRICS_DIR = Path(r"C:\WinClaw_Vault\_metrics")
EVAL_DIR = METRICS_DIR / "eval"
CONFLICTS_DIR = METRICS_DIR / "conflicts"
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\_metrics")
HEALTH_OUTPUT = Path(r"C:\WinClaw_Vault\outputs\health")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

QUESTIONS_FILE = EVAL_DIR / "questions.yaml"


def find_latest(pattern):
    files = sorted(Path(EVAL_DIR).glob(pattern))
    return files[-1] if files else None


def find_latest_conflicts(pattern):
    files = sorted(CONFLICTS_DIR.glob(pattern))
    return files[-1] if files else None


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def load_yaml(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return None


def load_markdown_report(path):
    """类似 .md 报告的首段摘要"""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.split("\n")
        summary_lines = []
        for line in lines:
            if line.startswith("#") or line.startswith("|") or line.strip() == "":
                continue
            summary_lines.append(line)
            if len(summary_lines) >= 5:
                break
        return "\n".join(summary_lines)[:300]
    except Exception:
        return ""


def generate_dashboard():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 🏗️ WinClaw v1.4 Phase 3a 评测仪表盘")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**模式**: 空运行（只读，不锁定）")
    lines.append("")

    # === 检查 verfügbar 数据源 ===
    q_data = load_yaml(QUESTIONS_FILE) if QUESTIONS_FILE.exists() else None
    fa_file = find_latest("report_dryrun_*.md")
    fa_json = find_latest("eval_raw_*.json")
    contrib_json = find_latest("contribution_raw_*.json")
    contrib_report = find_latest("contribution_report_*.md")
    sem_conf_json = find_latest("semantic_conflict_raw_*.json")
    sem_conf_report = find_latest("semantic_conflict_report_*.md")
    prio_json = find_latest("prioritization_raw_*.json")
    prio_report = find_latest("prioritization_report_*.md")

    fa_data = load_json(fa_json) if fa_json else None
    contrib_data = load_json(contrib_json) if contrib_json else None
    sem_conf_data = load_json(sem_conf_json) if sem_conf_json else None
    prio_data = load_json(prio_json) if prio_json else None

    # === 1. FA 摘要 ===
    lines.append("## 一、Faithfulness 评测结果")
    if fa_data:
        scores = [r["faithfulness_avg"] for r in fa_data]
        n = len(fa_data)
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|:---|---:|")
        lines.append(f"| 问题数 | {n} |")
        if scores:
            lines.append(f"| FA 均值 | {sum(scores)/n:.4f} |")
            lines.append(f"| FA 中位数 | {sorted(scores)[n//2]:.4f} |")
            lines.append(f"| FA 最小值 | {min(scores):.4f} |")
            lines.append(f"| FA 最大值 | {max(scores):.4f} |")
            lines.append(f"| 低分(<0.6) | {sum(1 for s in scores if s < 0.6)}/{n} |")
        # 域分布
        domain_fa = defaultdict(list)
        for r in fa_data:
            domain_fa[r.get("domain", "unknown")].append(r["faithfulness_avg"])
        lines.append("| 域 | 题数 | 均值 |")
        for d, sl in sorted(domain_fa.items()):
            lines.append(f"| {d} | {len(sl)} | {sum(sl)/len(sl):.4f} |")
        # 全量表
        lines.append("| 题号 | FA | 主张数 |")
        for r in sorted(fa_data, key=lambda x: x["faithfulness_avg"]):
            lines.append(f"| {r['id']} | {r['faithfulness_avg']:.3f} | {r['claim_count']} |")
    else:
        lines.append("（无数据）")
    lines.append("")

    # === 2. 贡献度摘要 ===
    lines.append("## 二、知识库贡献度")
    if contrib_data:
        total_weighted = sum(c.get("weighted_sum", 0) for c in contrib_data)
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|:---|---:|")
        lines.append(f"| 命中文件数 | {len(contrib_data)} |")
        lines.append(f"| 总命中次数 | {sum(c.get('hits', 0) for c in contrib_data)} |")
        lines.append(f"| Top5 贡献 | {sum(c.get('weighted_sum', 0) for c in contrib_data[:5]):.1f}/{total_weighted:.1f} |")
        if total_weighted > 0:
            lines.append(f"| Top5 占比 | {sum(c.get('weighted_sum', 0) for c in contrib_data[:5])/total_weighted*100:.1f}% |")
        gini = _gini([c.get("weighted_sum", 0) for c in contrib_data])
        lines.append(f"| 基尼系数 | {gini:.4f} |")
        # 按域统计
        domain_contrib = defaultdict(lambda: {"hits": 0, "docs": 0})
        for c in contrib_data:
            d = c.get("domain", "unknown")
            domain_contrib[d]["hits"] += c.get("hits", 0)
            domain_contrib[d]["docs"] += 1
        lines.append("| 域 | 命中文档 | 总命中 |")
        for d, s in sorted(domain_contrib.items()):
            lines.append(f"| {d} | {s['docs']} | {s['hits']} |")
        # Top10
        lines.append("| # | 文件 | 命中 | 加权分 | 占比 |")
        for i, c in enumerate(contrib_data[:10], 1):
            pct = c.get("dominance", 0) * 100
            lines.append(f"| {i} | {c.get('rel_path', '?')[:50]} | {c['hits']} | {c['weighted_sum']:.1f} | {pct:.2f}% |")
    else:
        lines.append("（无数据）")
    lines.append("")

    # === 3. 语义冲突摘要 ===
    lines.append("## 三、语义冲突")
    if sem_conf_data:
        real_conflicts = [c for c in sem_conf_data if c.get("conflict_label") == "潜在冲突"]
        high_overlap = [c for c in sem_conf_data if c.get("jaccard_similarity", 0) > 0.3]
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|:---|---:|")
        lines.append(f"| 总文档对 | {len(sem_conf_data)} |")
        lines.append(f"| 潜在冲突 | {len(real_conflicts)} |")
        lines.append(f"| 高重叠(J>0.3) | {len(high_overlap)} |")
        if sem_conf_report:
            summary = load_markdown_report(sem_conf_report)
            if summary:
                lines.append(f"\n报告摘要:\n{summary}")
    else:
        lines.append("（无数据）")
    lines.append("")

    # === 4. 优先级排序摘要 ===
    lines.append("## 四、冲突优先级")
    if prio_data:
        p0 = [p for p in prio_data if p.get("priority_score", 0) >= 30]
        lines.append(f"| 指标 | 值 |")
        lines.append(f"|:---|---:|")
        lines.append(f"| 已排序 | {len(prio_data)} |")
        lines.append(f"| P0(≥30) | {len(p0)} |")
        if prio_data:
            lines.append(f"| 最高分 | {prio_data[0]['rel_path']} ({prio_data[0]['priority_score']}) |")
        # P0 明细
        if p0:
            lines.append("\n### P0 修复清单")
            for p in p0[:15]:
                lines.append(f"- **{p['rel_path']}** (得分: {p['priority_score']}, 冲突: {p['conflict_type']}, 命中: {p['hit_cnt']})")
    else:
        lines.append("（无数据）")
    lines.append("")

    # === 5. 总体评分 ===
    lines.append("## 五、Phase 3a 总体评分")
    score = 0
    max_score = 0

    # FA: 中位数高于 0.65 为 10 分
    max_score += 10
    if fa_data:
        scores = [r["faithfulness_avg"] for r in fa_data]
        med = sorted(scores)[len(scores)//2]
        if med >= 0.75:
            score += 10
        elif med >= 0.65:
            score += 7
        elif med >= 0.55:
            score += 5
        else:
            score += 3
        lines.append(f"- Faithfulness 中位数 {med:.3f}: {score}/10（≥0.65→7, ≥0.75→10）")

    # 贡献度: 基尼系数适中(0.3-0.7) = 10分
    max_score += 10
    if contrib_data:
        gini = _gini([c.get("weighted_sum", 0) for c in contrib_data])
        if 0.3 <= gini <= 0.7:
            score += 10
        elif gini < 0.3:
            score += 5  # 过于分散
        else:
            score += 5  # 过度集中
        lines.append(f"- 贡献度基尼系数 {gini:.3f}: {'10/10（合理集中度）' if 0.3 <= gini <= 0.7 else '5/10'}")

    # 无矛盾语义冲突 = 10分
    max_score += 10
    real_conflict_count = len([c for c in (sem_conf_data or []) if c.get("conflict_label") == "潜在冲突"])
    if real_conflict_count == 0:
        score += 10
        lines.append(f"- 语义矛盾 0 对: 10/10（完美）")
    elif real_conflict_count <= 5:
        score += 7
        lines.append(f"- 语义矛盾 {real_conflict_count} 对: 7/10")
    else:
        score += 3
        lines.append(f"- 语义矛盾 {real_conflict_count} 对: 3/10（需要处理）")

    lines.append("")
    lines.append(f"**总分**: {score}/{max_score}")
    bars = "█" * int(score / max_score * 20) if max_score > 0 else ""
    lines.append(f"**进度**: [{bars:.20}] {score/max_score*100:.0f}%")
    lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.4 Phase 3a eval_dashboard_renderer · 空运行模式*")
    return "\n".join(lines)


def _gini(values):
    """计算基尼系数"""
    sorted_v = sorted(values)
    n = len(sorted_v)
    if n == 0 or sum(sorted_v) == 0:
        return 0.0
    return (2 * sum((i + 1) * v for i, v in enumerate(sorted_v)) / (n * sum(sorted_v))) - (n + 1) / n


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "dashboard.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def main():
    print("[dashboard] 汇聚 Phase 3a 全部 6 步数据...")
    log_result("INIT", "开始渲染评测仪表盘")

    HEALTH_OUTPUT.mkdir(parents=True, exist_ok=True)
    report = generate_dashboard()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = HEALTH_OUTPUT / f"eval_dashboard_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"报告: {report_path}")

    latest_path = HEALTH_OUTPUT / "eval_dashboard_latest.md"
    latest_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"最新版: {latest_path}")

    print(f"\n[dashboard] ✅ 完成")
    print(f"  仪表盘: {report_path}")
    print(f"  最新版: {latest_path}")


if __name__ == "__main__":
    main()
