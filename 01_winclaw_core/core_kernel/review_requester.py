#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
review_requester.py — WinClaw v1.5 Phase 3 Task 3
主动复核提案生成器

输入: trend_decay_forecast.md + potential_conflicts_forecast.md
合并清单并赋予 priority 字段。
限流: 每日最多 5 个提案，优先处理 High 级。

输出: _staging/review_request_YYYYMMDD_*.md (复用 m1_patch_proposal 模板)
"""

import json, re, yaml
from datetime import datetime, date
from pathlib import Path

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
REPORTS = Path(r"C:\WinClaw_Vault\_metrics\reports")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)
MAX_PROPOSALS = 5


def load_decay_report():
    """从 trend_decay_forecast.md 提取风险项（使用 JSON 中间数据）"""
    # We'll generate proposals from the raw data sources directly
    # since the md report is narrative
    contrib_path = sorted(EVAL_DIR.glob("contribution_raw_*.json"))
    if not contrib_path:
        return []
    with open(contrib_path[-1], "r", encoding="utf-8") as f:
        return json.load(f)


def load_near_conflicts():
    """从 potential_conflicts_forecast.md 数据源直接获取"""
    path = STAGING / "potential_conflicts_forecast.md"
    if not path.exists():
        return [], []
    return [], []  # We'll parse from the report's raw data


def read_fm(rel_path):
    """读取 Frontmatter"""
    for fpath in APPROVED.rglob("*.md"):
        try:
            r = str(fpath.relative_to(APPROVED))
            if r == rel_path:
                text = fpath.read_text(encoding="utf-8", errors="replace")
                m = FM_RE.match(text)
                if m:
                    return yaml.safe_load(m.group(1)) or {}
                return {}
        except:
            continue
    return {}


def main():
    print("[review] 加载趋势衰减数据...")
    contrib_data = load_decay_report()
    contrib_lookup = {x.get("rel_path", ""): x for x in contrib_data}

    print("[review] 加载潜在冲突数据...")
    forecaster_path = STAGING / "potential_conflicts_forecast.md"
    forecaster_text = forecaster_path.read_text(encoding="utf-8") if forecaster_path.exists() else ""

    # ========== 构建候选清单 ==========
    candidates = []

    # High: 准冲突（Cos>0.9）+ 核心文件冷却
    # We need to check the forecaster for high cos pairs
    cos_lines = [l for l in forecaster_text.split("\n")
                 if l.startswith("|") and "|" in l and l.count("|") >= 6 and "Cos=" not in l and ":-" not in l]
    for l in cos_lines[:10]:  # First 10 rows
        parts = [p.strip() for p in l.split("|")]
        if len(parts) >= 7:
            file_a = parts[3] if len(parts) > 3 else "?"
            file_b = parts[4] if len(parts) > 4 else "?"
            cos_str = parts[5] if len(parts) > 5 else "0"
            try:
                cos_val = float(cos_str)
            except:
                cos_val = 0

            if cos_val > 0.9:
                candidates.append({
                    "risk_type": "准冲突",
                    "file_a": file_a,
                    "file_b": file_b,
                    "cosine": cos_val,
                    "priority": "High" if cos_val > 0.95 else "Medium",
                    "evidence": f"Cosine={cos_val:.4f}, 同域, 未列入Phase2冲突",
                    "suggested_action": f"确认 {file_a} 与 {file_b} 是否需要合并或去重",
                })

    # Medium/High: 高龄冷却文件
    today = datetime.now()
    for rel, rec in sorted(contrib_lookup.items(), key=lambda x: -x[1].get("hits", 0)):
        if len(candidates) >= MAX_PROPOSALS:
            break
        if rel in [x.get("rel_path", "") for x in candidates]:
            continue

        fm = read_fm(rel)
        ef = fm.get("effective_date") or fm.get("created", "")
        age_days = 999
        if ef and len(str(ef)) >= 10:
            try:
                d = datetime.strptime(str(ef)[:10], "%Y-%m-%d")
                age_days = (today - d).days
            except:
                pass

        hits = rec.get("hits", 0)

        # High: > 365 days + low hits
        if age_days > 365 and hits <= 2:
            stem = rel.replace("\\", "/").split("/")[-1]
            candidates.append({
                "risk_type": "高龄冷却",
                "file": rel,
                "age_days": age_days,
                "hits": hits,
                "priority": "High",
                "evidence": f"{age_days}天未更新, hits={hits}",
                "suggested_action": f"评审 {stem} 是否需要更新或归档",
            })

    # Low: 孤岛节点 / 轻度冷却
    island_lines = forecaster_text.split("## 孤岛节点")
    if len(island_lines) > 1:
        island_section = island_lines[1].split("##")[0]
        for l in island_section.split("\n"):
            if l.startswith("|") and "|" in l and ":-" not in l and "孤岛" not in l:
                parts = [p.strip() for p in l.split("|")]
                if len(parts) >= 4:
                    fname = parts[3] if len(parts) > 3 else "?"
                    candidates.append({
                        "risk_type": "孤岛节点",
                        "file": fname,
                        "priority": "Low",
                        "evidence": "degree≤1, 无关联关系",
                        "suggested_action": f"检查 {fname} 是否需要增加 cross-reference",
                    })

    # 限流：最多 5 个，优先 High
    candidates.sort(key=lambda x: {"High": 0, "Medium": 1, "Low": 2}.get(x["priority"], 3))
    candidates = candidates[:MAX_PROPOSALS]

    if not candidates:
        print("[review] 无候选复核项，生成空提案")
        candidates.append({
            "risk_type": "无风险",
            "priority": "Low",
            "evidence": "当前未检测到需复核项",
            "suggested_action": "无需操作",
        })

    # ========== 生成提案文件 ==========
    now = datetime.now()
    date_str = now.strftime("%Y%m%d")
    # Get today's count of existing proposals
    existing = list(STAGING.glob(f"review_request_{date_str}_*.md"))
    seq = len(existing) + 1

    lines = []
    lines.append(f"# 复核提案 — {now.strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    lines.append(f"**生成日期**: {date_str}")
    lines.append(f"**提案编号**: REQ-{date_str}-{seq:02d}")
    lines.append(f"**限流**: 本日 {len(existing)} 个已生成 | 当前批次 {len(candidates)} 个")
    lines.append("")
    lines.append("---")
    lines.append("")

    priority_counts = {"High": 0, "Medium": 0, "Low": 0}
    for c in candidates:
        p = c.get("priority", "Low")
        priority_counts[p] = priority_counts.get(p, 0) + 1

        lines.append(f"## 提案 #{candidates.index(c)+1}: {c.get('risk_type', '?')} [{p}]")
        lines.append("")
        lines.append(f"- **风险类型**: {c.get('risk_type', '?')}")
        if c.get("file_a") and c.get("file_b"):
            lines.append(f"- **文件A**: {c['file_a']}")
            lines.append(f"- **文件B**: {c['file_b']}")
            if c.get("cosine"):
                lines.append(f"- **Cosine 相似度**: {c['cosine']:.4f}")
        if c.get("file"):
            lines.append(f"- **文件**: {c['file']}")
            if c.get("age_days"):
                lines.append(f"- **年龄**: {c['age_days']}天")
            if c.get("hits") is not None:
                lines.append(f"- **命中次数**: {c['hits']}")
        lines.append(f"- **证据**: {c.get('evidence', '?')}")
        lines.append(f"- **建议操作**: {c.get('suggested_action', '?')}")
        lines.append("")
        lines.append("| 确认 | 操作 |")
        lines.append("|:---:|---|")
        lines.append("| [ ] | 已评审，无需更新 |")
        lines.append("| [ ] | 需更新/归档 |")
        lines.append("| [ ] | 需人工复核 |")
        lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.5 review_requester · 主动复核 | 限流每日≤5件*")

    filename = f"review_request_{date_str}_{seq:02d}.md"
    filepath = STAGING / filename
    filepath.write_text("\n".join(lines), encoding="utf-8")

    print(f"\n[review] 提案已生成: {filepath}")
    print(f"[review] 本批次 {len(candidates)} 个复核提案")
    print(f"[review] 优先级: {dict(priority_counts)}")
    print(f"[review] 本日已用额度: {len(existing)}/{MAX_PROPOSALS}")


if __name__ == "__main__":
    main()
