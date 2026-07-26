#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conflict_arbitrator.py — WinClaw v1.5 Phase 2 Task 2
证据权重仲裁器（定量层）

读取 conflict_classifier.py 的输出（conflict_classification.json），
对每个冲突项应用差异化仲裁策略。

权重公式:
  Score = DateWeight × TrustLevel × Confidence × (1.2 if SameDomain) × (1.1 if HasCitation)

差异化应用:
  A类（同名异义）: 权重仅决定"哪个ID重命名"
  B类（版本迭代）: 权重高者胜出（保留最新），低者标记 superseded_by
  C类（重复冗余）: 权重高者保留，低者推荐 _archive/

输出:
  - _metrics/reports/conflict_arbitration_66.md
  - _staging/arb_config.json（供 Task 3 ADR 生成使用）
"""

import os, re, json
from datetime import datetime, date
from pathlib import Path

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
REPORTS = Path(r"C:\WinClaw_Vault\_metrics\reports")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)

# 权重常量
TRUST_LEVEL_WEIGHT = {"L1": 0.8, "L2": 0.9, "L3": 1.0}
SAME_DOMAIN_BONUS = 1.2
HAS_CITATION_BONUS = 1.1
CITATION_PATTERN = re.compile(r'relates|references|supersedes|superseded_by', re.IGNORECASE)


def load_classification():
    """从 conflict_classifier.py 加载分类结果"""
    path = EVAL_DIR / "conflict_classification.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_frontmatter(rel_path):
    """读取文件的 Frontmatter"""
    for fpath in APPROVED.rglob("*.md"):
        try:
            r = str(fpath.relative_to(APPROVED))
            if r == rel_path:
                text = fpath.read_text(encoding="utf-8", errors="replace")
                m = FM_RE.match(text)
                if m:
                    fm = __import__('yaml').safe_load(m.group(1)) or {}
                    return fm, text
                return {}, text
        except Exception:
            continue
    return {}, ""


def compute_date_weight(fm):
    """
    日期权重：基于 updated 或 created 字段。
    最新文件 = 1.0，每早1年减0.1，最低0.5。
    """
    today = datetime.now()

    for field in ["updated", "created", "effective_date"]:
        val = fm.get(field, "")
        if val:
            try:
                d = datetime.strptime(str(val)[:10], "%Y-%m-%d")
                years_old = (today - d).days / 365.0
                return max(0.5, min(1.0, 1.0 - years_old * 0.1))
            except (ValueError, TypeError):
                continue
    return 0.8  # 无日期信息的默认值


def compute_trust_weight(fm):
    """信任等级权重：L3=1.0, L2=0.9, L1=0.8"""
    tl = fm.get("trust_level", "L1")
    return TRUST_LEVEL_WEIGHT.get(tl, 0.8)


def compute_confidence(fm, hit_cnt=0):
    """
    置信度：基于 citation 数量和命中次数。
    0 citation + 0 hit = 0.5（基线）
    """
    relates = fm.get("relates", "")
    citation_count = 0
    if isinstance(relates, list):
        citation_count = len(relates)
    elif isinstance(relates, str) and relates.strip():
        citation_count = 1

    has_citation = citation_count > 0
    hit_bonus = min(0.3, hit_cnt * 0.05)
    citation_bonus = 0.2 if has_citation else 0

    return 0.5 + hit_bonus + citation_bonus


def compute_single_score(rel_path, fm, hit_cnt, peer_rel=None, peer_fm=None):
    """计算单文件的仲裁得分"""
    date_w = compute_date_weight(fm)
    trust_w = compute_trust_weight(fm)
    conf = compute_confidence(fm, hit_cnt)

    score = date_w * trust_w * conf

    # 同域加成 (if peer provided and same domain)
    if peer_rel:
        d1 = rel_path.split("/")[0] if "/" in rel_path else (rel_path.split("\\")[0] if "\\" in rel_path else "")
        d2 = peer_rel.split("/")[0] if "/" in peer_rel else (peer_rel.split("\\")[0] if "\\" in peer_rel else "")
        if d1 and d2 and d1 == d2:
            score *= SAME_DOMAIN_BONUS

    # 引文加成
    relates = fm.get("relates", "")
    if isinstance(relates, list) and relates:
        score *= HAS_CITATION_BONUS
    elif isinstance(relates, str) and relates.strip():
        score *= HAS_CITATION_BONUS

    return score


def arbitrate(classification):
    """对每个冲突项进行仲裁"""
    results = {}
    config = classification.get("classification", {})

    for rel, info in config.items():
        category = info["category"]
        mode = info["arb_mode"]
        domain = info["domain"]
        base_score = info["score"]
        a_peers = info.get("A_peers", [])
        c_peers = info.get("C_peers", [])

        # 读取本文件 Frontmatter
        fm, _ = read_frontmatter(rel)
        hit_cnt = info.get("hits", 0)

        if mode == "rename" and a_peers:
            # A类：找出哪个应重命名
            peer_scores = []
            for p in a_peers:
                p_fm, _ = read_frontmatter(p)
                p_score = compute_single_score(p, p_fm, 0, peer_rel=rel, peer_fm=fm)
                peer_scores.append({"peer": p, "score": round(p_score, 4)})

            own_score = compute_single_score(rel, fm, hit_cnt)

            # 分数低的那个需要重命名
            all_scored = [{"file": rel, "score": round(own_score, 4)}] + peer_scores
            all_scored.sort(key=lambda x: -x["score"])

            results[rel] = {
                "category": "A",
                "mode": "rename",
                "scores": all_scored,
                "recommendation": f"保留 {all_scored[0]['file']}，重命名 {all_scored[-1]['file']} 并增加 related_to 关联",
            }

        elif mode == "version" and c_peers:
            # B类 + 有C类伙伴：对比
            peer_scores = []
            for p in c_peers:
                p_fm, _ = read_frontmatter(p)
                p_score = compute_single_score(p, p_fm, 0, peer_rel=rel, peer_fm=fm)
                peer_scores.append({"peer": p, "score": round(p_score, 4)})

            own_score = compute_single_score(rel, fm, hit_cnt)

            all_scored = [{"file": rel, "score": round(own_score, 4)}] + peer_scores
            all_scored.sort(key=lambda x: -x["score"])

            winner = all_scored[0]
            loser = all_scored[-1]
            results[rel] = {
                "category": "B",
                "mode": "version",
                "scores": all_scored,
                "recommendation": f"保留 {winner['file']} (score={winner['score']:.3f})，标记 {loser['file']} 为 superseded_by:{winner['file']}",
            }

        elif mode == "version":
            # B类纯版本（孤立，无C类伙伴）
            own_score = compute_single_score(rel, fm, hit_cnt)
            results[rel] = {
                "category": "B",
                "mode": "version",
                "scores": [{"file": rel, "score": round(own_score, 4)}],
                "recommendation": f"孤立版本文件 score={own_score:.3f}，建议检查是否需补版本号关联",
            }

        elif mode == "merge" and c_peers:
            # C类：对比
            peer_scores = []
            for p in c_peers:
                p_fm, _ = read_frontmatter(p)
                p_score = compute_single_score(p, p_fm, 0, peer_rel=rel, peer_fm=fm)
                peer_scores.append({"peer": p, "score": round(p_score, 4)})

            own_score = compute_single_score(rel, fm, hit_cnt)

            all_scored = [{"file": rel, "score": round(own_score, 4)}] + peer_scores
            all_scored.sort(key=lambda x: -x["score"])

            winner = all_scored[0]
            loser = all_scored[-1]
            results[rel] = {
                "category": "C",
                "mode": "merge",
                "scores": all_scored,
                "recommendation": f"保留 {winner['file']} (score={winner['score']:.3f})，建议归档 {loser['file']} 至 _archive/",
            }

        else:
            # 兜底
            own_score = compute_single_score(rel, fm, hit_cnt)
            results[rel] = {
                "category": category,
                "mode": mode,
                "scores": [{"file": rel, "score": round(own_score, 4)}],
                "recommendation": f"未匹配仲裁策略 (cat={category}, mode={mode})",
            }

    return results


def generate_report(results, stats):
    """生成仲裁报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 冲突仲裁报告 — WinClaw v1.5 Phase 2")
    lines.append(f"**生成时间**: {now}")
    lines.append("")
    lines.append(f"## 仲裁统计")
    lines.append(f"| 类别 | 数量 | 仲裁策略 |")
    lines.append(f"|:---:|:---:|---|")
    lines.append(f"| A（同名异义） | {stats.get('A', 0)} | 重命名低分项 |")
    lines.append(f"| B（版本迭代） | {stats.get('B', 0)} | 保留最新/高信度 |")
    lines.append(f"| C（重复冗余） | {stats.get('C', 0)} | 保留高者，归档低者 |")
    lines.append("")

    lines.append("## 权重公式")
    lines.append("`Score = DateWeight x TrustLevel x Confidence x (1.2 if SameDomain) x (1.1 if Citation)`")
    lines.append("")
    lines.append("| 因子 | 取值范围 | 说明 |")
    lines.append("|:---|---:|:---|")
    lines.append("| DateWeight | 0.5~1.0 | 越新越高，每早1年减0.1 |")
    lines.append("| TrustLevel | 0.8~1.0 | L3=1.0, L2=0.9, L1=0.8 |")
    lines.append("| Confidence | 0.5~1.0 | 基线0.5+命中数加成+引文加成 |")
    lines.append("| SameDomain | 1.2x | 同域文档配对 |")
    lines.append("| Citation | 1.1x | 有 relaties 引文关系 |")
    lines.append("")

    lines.append("## 详细裁定")
    for rel, r in sorted(results.items(), key=lambda x: -x[1]["scores"][0]["score"]):
        stem = rel.replace("\\", "/").split("/")[-1]
        lines.append(f"### {stem}")
        lines.append(f"- **路径**: `{rel}`")
        lines.append(f"- **类别**: {r['category']} | **模式**: {r['mode']}")
        lines.append(f"- **分数**:")
        for s in r["scores"]:
            sf = s["file"].replace("\\", "/").split("/")[-1]
            lines.append(f"  - {sf}: {s['score']:.3f}")
        lines.append(f"- **建议**: {r['recommendation']}")
        lines.append("")

    lines.append("## Top-5 争议最大的冲突")
    top5 = sorted(results.items(), key=lambda x: -x[1]["scores"][0]["score"])[:5]
    for i, (rel, r) in enumerate(top5, 1):
        stem = rel.replace("\\", "/").split("/")[-1]
        lines.append(f"{i}. **{stem}** — {r['recommendation'][:50]}...")
    lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.5 conflict_arbitrator · 证据权重仲裁*")
    return "\n".join(lines)


def main():
    print("[arbitrator] 加载分类配置...")
    classification = load_classification()
    stats = classification.get("stats", {})

    print("[arbitrator] 执行证据权重仲裁...")
    results = arbitrate(classification)

    print(f"\n[arbitrator] 仲裁结果:")
    for cat in ["A", "B", "C"]:
        cat_items = {k: v for k, v in results.items() if v["category"] == cat}
        print(f"  {cat}类: {len(cat_items)} 项已仲裁")

    report = generate_report(results, stats)
    REPORTS.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS / "conflict_arbitration_66.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"\n[arbitrator] 报告已生成: {report_path}")

    # 输出 ADR 配置供 Task 3
    output = {
        "generated_at": datetime.now().isoformat(),
        "results": results,
        "stats": stats,
    }
    config_path = EVAL_DIR / "arbitration_result.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"[arbitrator] ADR 配置: {config_path}")

    # Print top-5
    sorted_results = sorted(results.items(), key=lambda x: -x[1]["scores"][0]["score"])
    print(f"\n[arbitrator] Top-5 争议冲突:")
    for i, (rel, r) in enumerate(sorted_results[:5], 1):
        stem = rel.replace("\\", "/").split("/")[-1]
        print(f"  {i}. {stem} [{r['category']}] ")


if __name__ == "__main__":
    main()
