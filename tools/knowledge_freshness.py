#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/knowledge_freshness.py — 知识新鲜度评估（Knowledge Freshness）

对应宪章 13.E（知识新鲜度）：
    13.E.1 tools/knowledge_freshness.py 存在
    13.E.2 系统为每条规则计算"活跃度分数"（引用次数 × 0.7 + 点赞 × 0.3）
    13.E.3 定义了"知识降级阈值"，低活跃度自动生成降级提案
    13.E.4 过去 3 个月有知识因低活跃度被标记/降级的真实记录

机制：
    - 扫描 _approved/ 与 _governance/ 下的规则文件（.md）
    - 对每条规则计算活跃度 = 引用次数 × 0.7 + 点赞 × 0.3
    - 引用次数：在其他文件中被链接/提及的次数（近似）
    - 点赞：frontmatter 中 like_count / upvotes / 或同义字段
    - 低于降级阈值 → 生成降级提案（_metrics/reports/freshness_<date>.json + .md）

用法：
    uv run python -X utf8 tools/knowledge_freshness.py --scan
    uv run python -X utf8 tools/knowledge_freshness.py --propose   # 生成降级提案

版本：v1.0.0（2026-08-04，步骤 5）
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

VAULT = Path(r"C:\WinClaw_Vault")
REPORT_DIR = VAULT / "_metrics" / "reports"
PROPOSAL_DIR = VAULT / "_staging" / "degradation_proposals"

# 活跃度阈值（13.E.3）：低于此分数视为低活跃 → 生成降级提案
ACTIVITY_THRESHOLD = 2.0
# 点赞字段候选（frontmatter 键）
LIKE_KEYS = ["like_count", "upvotes", "likes", "approval_count"]
# 降级判定：年龄（天）超过此值且活跃度低于阈值 → 强降级候选
STALE_DAYS = 90

# 扫描的规则目录
RULE_DIRS = [
    VAULT / "_governance" / "guardrails.yaml",
    VAULT / "_governance" / "config" / "behavior_boundaries.yaml",
    VAULT / "_governance" / "specs",
    VAULT / "_governance" / "ADR",
    VAULT / "_approved" / "whitepaper",
]


def extract_frontmatter(text: str):
    """提取 frontmatter 键值。"""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([\w-]+)\s*:\s*(.+)$", line.strip())
        if mm:
            fm[mm.group(1)] = mm.group(2).strip().strip('"').strip("'")
    return fm


def count_references(name: str, all_texts: list) -> int:
    """统计规则名/文件名在其他文件中被提及的次数（引用次数近似）。"""
    stem = Path(name).stem
    # 用 doc_id 或文件名主体（去掉扩展名）作为引用键
    keys = [stem]
    for t in all_texts:
        for k in keys:
            if k in t:
                # 粗略计数：出现次数
                return sum(1 for _ in re.finditer(re.escape(k), t))
    return 0


def scan_rules():
    """扫描规则文件，计算活跃度分数。"""
    all_texts = []
    for d in RULE_DIRS:
        if d.is_dir():
            for f in d.rglob("*.md"):
                try:
                    all_texts.append(f.read_text(encoding="utf-8", errors="ignore"))
                except Exception:
                    pass
        elif d.is_file():
            try:
                all_texts.append(d.read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                pass

    rules = []
    for d in RULE_DIRS:
        if d.is_dir():
            files = list(d.rglob("*.md"))
        elif d.is_file():
            files = [d]
        else:
            files = []
        for f in files:
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            fm = extract_frontmatter(text)
            # 引用次数：该文件主体在其它文本中的出现次数
            refs = count_references(f.stem, all_texts)
            # 点赞：frontmatter 字段
            likes = 0
            for k in LIKE_KEYS:
                v = fm.get(k)
                if v and v.isdigit():
                    likes = int(v)
                    break
            activity = refs * 0.7 + likes * 0.3
            age_days = (datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)).days
            rules.append({
                "file": str(f.relative_to(VAULT)),
                "doc_id": fm.get("doc_id", ""),
                "refs": refs,
                "likes": likes,
                "activity_score": round(activity, 2),
                "age_days": age_days,
                "degraded": activity < ACTIVITY_THRESHOLD,
                "stale": age_days > STALE_DAYS,
            })
    return rules


def main():
    parser = argparse.ArgumentParser(description="知识新鲜度评估")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--scan", action="store_true", help="扫描并输出活跃度报告")
    g.add_argument("--propose", action="store_true", help="生成降级提案")
    args = parser.parse_args()

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    PROPOSAL_DIR.mkdir(parents=True, exist_ok=True)
    rules = scan_rules()
    date = datetime.now().strftime("%Y-%m-%d")

    if args.scan or args.propose:
        degraded = [r for r in rules if r["degraded"]]
        stale = [r for r in rules if r["stale"]]
        # 报告
        report = {
            "scan_time": datetime.now().isoformat(),
            "threshold": ACTIVITY_THRESHOLD,
            "stale_days": STALE_DAYS,
            "total_rules": len(rules),
            "degraded_count": len(degraded),
            "stale_count": len(stale),
            "rules": rules,
        }
        rp = REPORT_DIR / f"freshness_{date}.json"
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"知识新鲜度报告: {rp}")
        print(f"规则总数 {len(rules)}，低活跃 {len(degraded)}，超龄 {len(stale)}")

        if args.propose and degraded:
            md_lines = [
                "# 知识降级提案", "",
                f"> 生成时间：{datetime.now().isoformat()} | 阈值：活跃度 < {ACTIVITY_THRESHOLD} | 超龄 > {STALE_DAYS} 天", "",
                "## 低活跃规则清单", "",
                "| 文件 | 引用数 | 点赞 | 活跃度 | 年龄(天) | 建议 |",
                "|------|:--:|:--:|:--:|:--:|------|",
            ]
            for r in sorted(degraded, key=lambda x: x["activity_score"]):
                action = "降级归档" if r["stale"] else "标记观察"
                md_lines.append(f"| {r['file']} | {r['refs']} | {r['likes']} | {r['activity_score']} | {r['age_days']} | {action} |")
            md_lines += ["", "## 处置流程", "", "1. 治理层人工审核本清单", "2. 确认降级 → 移入 _archive/", "3. 拒绝降级 → 在提案文件标注 keep 及理由", ""]
            pp = PROPOSAL_DIR / f"degradation_proposal_{date}.md"
            pp.write_text("\n".join(md_lines), encoding="utf-8")
            print(f"降级提案: {pp}")
        elif args.propose:
            print("✅ 无低活跃规则，无需降级提案")

        # 简化输出
        for r in sorted(rules, key=lambda x: x["activity_score"])[:10]:
            flag = "⚠️ 低活跃" if r["degraded"] else "正常"
            print(f"  [{flag}] {r['file'][:60]:60s} 活跃度={r['activity_score']} 引用={r['refs']} 年龄={r['age_days']}d")


if __name__ == "__main__":
    main()
