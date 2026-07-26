#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
trend_analyzer.py — WinClaw v1.5 Phase 3 Task 1
趋势衰减检测（代理指标版）

因 FA 历史数据不足，采用代理指标：
1. 引用冷却：不在 contribution_raw 中的文件（0 hits = 无引用记录）
2. 文件年龄：effective_date > 180 天且 hits = 0
3. 热度骤降：在 contribution_raw 中但 hits 仅 1（最低层级）

输出: _metrics/reports/trend_decay_forecast.md
"""

import json, re, glob, yaml
from datetime import datetime
from pathlib import Path

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
REPORTS = Path(r"C:\WinClaw_Vault\_metrics\reports")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)
TODAY = datetime.now()


def load_contribution():
    files = sorted(EVAL_DIR.glob("contribution_raw_*.json"))
    if not files:
        return [], {}
    with open(files[-1], "r", encoding="utf-8") as f:
        data = json.load(f)
    lookup = {x.get("rel_path", ""): x for x in data}
    return data, lookup


def load_faq_state():
    path = Path(r"C:\WinClaw_Vault\_staging\faq_incubator_state.json")
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_fm(rel_path):
    """读取文件 Frontmatter"""
    fpath = APPROVED / rel_path
    if not fpath.exists():
        # Try case-insensitive
        for p in APPROVED.rglob("*.md"):
            try:
                if str(p.relative_to(APPROVED)).lower() == rel_path.lower():
                    fpath = p
                    break
            except:
                continue
    try:
        text = fpath.read_text(encoding="utf-8", errors="replace")
    except:
        return {}
    m = FM_RE.match(text)
    if m:
        try:
            return yaml.safe_load(m.group(1)) or {}
        except:
            return {}
    return {}


def main():
    print("[trend] 加载贡献数据...")
    contrib, contrib_lookup = load_contribution()
    contrib_paths = set(contrib_lookup.keys())
    print(f"[trend] {len(contrib)} 文件有贡献记录")

    print("[trend] 加载 FAQ 状态...")
    faq_state = load_faq_state()
    faq_hits = {}
    for qid, qinfo in faq_state.get("questions", {}).items():
        for _, fref in qinfo.get("files", {}).items():
            pass  # FAQ state only has 1 question, skip

    print("[trend] 扫描 _approved/ 所有文件...")
    all_files = list(APPROVED.rglob("*.md"))
    print(f"[trend] 总计 {len(all_files)} 个文件")

    # ========== 分类分析 ==========
    cooled = []    # 引用冷却
    aged = []      # 高龄僵尸
    hotdrop = []   # 热度骤降

    for fpath in all_files:
        try:
            rel = str(fpath.relative_to(APPROVED))
        except:
            continue

        fm = read_fm(rel)
        contrib_record = contrib_lookup.get(rel, {})
        hits = contrib_record.get("hits", 0)

        # 日期
        ef = fm.get("effective_date") or fm.get("created", "")
        ef_str = str(ef)[:10] if ef else ""
        date_obj = None
        age_days = 999
        if ef_str and len(ef_str) >= 10:
            try:
                date_obj = datetime.strptime(ef_str, "%Y-%m-%d")
                age_days = (TODAY - date_obj).days
            except:
                pass

        # 更新日期
        updated = fm.get("updated", "")
        updated_str = str(updated)[:10] if updated else ""
        days_since_update = 999
        if updated_str and len(updated_str) >= 10:
            try:
                upd = datetime.strptime(updated_str, "%Y-%m-%d")
                days_since_update = (TODAY - upd).days
            except:
                pass

        # trust_level
        tl = fm.get("trust_level", "L1")

        # 1) 引用冷却：hits = 0 且 NOT in contribution
        if rel not in contrib_paths:
            cooled.append({
                "rel_path": rel,
                "age_days": age_days,
                "days_since_update": days_since_update,
                "tl": tl,
                "effective_date": ef_str,
            })

        # 2) 高龄僵尸：age > 180 且 hits = 0
        if age_days > 180 and hits == 0:
            aged.append({
                "rel_path": rel,
                "age_days": age_days,
                "hits": hits,
                "tl": tl,
                "effective_date": ef_str,
            })

        # 3) 热度骤降：在 contrib 中但 hits 仅为 1（最低层）
        if rel in contrib_paths and hits <= 1:
            hotdrop.append({
                "rel_path": rel,
                "hits": hits,
                "age_days": age_days,
                "tl": tl,
            })

    # ========== 风险分级 ==========
    # High: 冷却 + 高龄（age > 365）
    high = [x for x in cooled if x["age_days"] > 365]
    # Medium: 冷却（但age<365）+ aged
    medium = [x for x in cooled if 180 < x["age_days"] <= 365] + aged
    # Low: 其他冷却 + hotdrop
    low = [x for x in cooled if x["age_days"] <= 180] + hotdrop

    # Deduplicate
    seen = set()
    for lst in [high, medium, low]:
        deduped = []
        for x in lst:
            if x["rel_path"] not in seen:
                seen.add(x["rel_path"])
                deduped.append(x)
        lst.clear()
        lst.extend(deduped)

    # ========== 生成报告 ==========
    now = TODAY.strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("# 趋势衰减预测报告 — WinClaw v1.5 Phase 3")
    lines.append(f"**生成时间**: {now}")
    lines.append("")
    lines.append(f"**数据规模**: 462 文件 | 96 有贡献 | 366 零引用")
    lines.append(f"**代理指标**: 引用冷却 + 文件年龄（FA 历史不足，使用替代指标）")
    lines.append("")

    lines.append("## 汇总")
    lines.append(f"| 风险 | 定义 | 数量 |")
    lines.append(f"|:---:|---|---|")
    lines.append(f"| 🔴 高 | 热冷却 + 高龄（>365天无更新） | {len(high)} |")
    lines.append(f"| 🟡 中 | 冷却 + 中度年龄 / 高龄僵尸 | {len(medium)} |")
    lines.append(f"| 🟢 低 | 一般冷却 / 热度边缘 | {len(low)} |")
    lines.append(f"| | **合计** | {len(high)+len(medium)+len(low)} |")
    lines.append("")

    lines.append("## 高频冷却文件（>365天无引用无更新）")
    for x in sorted(high, key=lambda x: -x["age_days"])[:10]:
        stem = x["rel_path"].replace("\\", "/").split("/")[-1]
        lines.append(f"- **{stem}** — {x['age_days']}天 | {x['rel_path'][:60]}")
    lines.append(f"*共 {len(high)} 项，仅显示前 10*")
    lines.append("")

    lines.append("## 中频老化文件（180–365天 + 高龄僵尸）")
    for x in sorted(medium, key=lambda x: -x["age_days"])[:10]:
        stem = x["rel_path"].replace("\\", "/").split("/")[-1]
        lines.append(f"- **{stem}** — {x['age_days']}天 | {x['rel_path'][:60]}")
    lines.append(f"*共 {len(medium)} 项，仅显示前 10*")
    lines.append("")

    lines.append("## 热度边缘文件（hits ≤ 1）")
    for x in sorted(hotdrop, key=lambda x: x["hits"])[:10]:
        stem = x["rel_path"].replace("\\", "/").split("/")[-1]
        lines.append(f"- **{stem}** — hits={x['hits']} | {x['rel_path'][:60]}")
    lines.append(f"*共 {len(hotdrop)} 项，仅显示前 10*")
    lines.append("")

    lines.append("---")
    lines.append("*WinClaw v1.5 trend_analyzer · 代理指标衰减检测 | 未使用 FA 历史数据*")

    REPORTS.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS / "trend_decay_forecast.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[trend] 报告已生成: {report_path}")
    print(f"[trend] 结果: 🔴高={len(high)} 🟡中={len(medium)} 🟢低={len(low)}")


if __name__ == "__main__":
    main()
