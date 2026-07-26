#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conflict_resolver.py — WinClaw v1.4 Phase 3b Task 3
冲突修复提案生成器（辅助工具，不修改原文件）。

读取 conflict_priority_raw_*.json 中的优先级排序结果，
对每个冲突文件对，提取 domain、relates、内容摘要，
生成修复建议输出到 _staging/conflict_fix_proposal_*.md。

使用方法:
  python conflict_resolver.py                          # 全量生成
  python conflict_resolver.py --quick                  # 只处理前5个
  python conflict_resolver.py --only-p0                # 只处理 P0 级别
"""

import os, re, yaml, json
from datetime import datetime
from pathlib import Path
from collections import defaultdict

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "conflict_resolver.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


def load_latest_prioritization():
    """加载最新优先级排序 JSON"""
    files = sorted(EVAL_DIR.glob("prioritization_raw_*.json"))
    if not files:
        return None
    latest = files[-1]
    with open(latest, "r", encoding="utf-8") as f:
        return json.load(f)


def load_contribution():
    """加载贡献度数据"""
    files = sorted(EVAL_DIR.glob("contribution_raw_*.json"))
    if not files:
        return {}
    latest = files[-1]
    with open(latest, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {entry.get("rel_path", ""): entry for entry in data}


def load_file_content(rel_path):
    """读取文件的正文和 Frontmatter"""
    for fpath in APPROVED.rglob("*.md"):
        try:
            r = str(fpath.relative_to(APPROVED))
            if r == rel_path:
                text = fpath.read_text(encoding="utf-8", errors="replace")
                m = FM_RE.match(text)
                body = text[m.end():].strip() if m else text.strip()
                fm = yaml.safe_load(m.group(1)) if m else {}
                return {"text": body, "fm": fm, "path": str(fpath)}
        except Exception:
            continue
    return None


def _get_summary(text, max_chars=200):
    """取正文摘要"""
    clean = re.sub(r'[#\*\-\>\|]', '', text).strip()
    return clean[:max_chars] + "..." if len(clean) > max_chars else clean


def generate_fix_proposal(prioritized, contrib, only_p0=False, limit=None):
    """为冲突文件生成修复提案"""
    if only_p0:
        items = [p for p in prioritized if p.get("priority_score", 0) >= 30]
    else:
        items = prioritized

    if limit:
        items = items[:limit]

    now = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    filename = f"conflict_fix_proposal_{now}.md"
    path = STAGING / filename

    lines = []
    lines.append(f"# 冲突修复提案")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**冲突总数**: {len(items)}")
    lines.append(f"**模式**: {'P0 仅' if only_p0 else '全部'}")
    lines.append("")
    lines.append("---")
    lines.append("")

    for i, item in enumerate(items, 1):
        rel = item.get("rel_path", "?")
        score = item.get("priority_score", 0)
        title = item.get("title", rel)
        conflict_type = item.get("conflict_type", "structural")
        doc_type = item.get("doc_type", "")
        hit_cnt = item.get("hit_cnt", 0)
        lifecycle = item.get("lifecycle_state", "")
        weighted = item.get("weighted_sum", 0)

        # 根据类型生成建议
        domain = rel.split("/")[0] if "/" in rel else (rel.split("\\")[0] if "\\" in rel else "")

        suggestions = []
        if conflict_type == "structural":
            if hit_cnt > 0:
                suggestions.append(f"**保留**：该文件命中 {hit_cnt} 次，高价值。保留当前版本。")
            else:
                suggestions.append(f"**考虑合并**：命中 {hit_cnt} 次，低贡献。可与关联文档合并后删除。")

            if doc_type in ("template", "rule"):
                suggestions.append(f"**模板/规则类**：检查 ID 前缀 {doc_type}，确保与同域其他文件不重复。")
                suggestions.append(f"建议：重命名为 {domain}_{doc_type}_{rel.split('/')[-1]}")

        # 贡献度分析
        contrib_info = contrib.get(rel, {})
        if contrib_info:
            c_hits = contrib_info.get("hits", 0)
            c_dominance = contrib_info.get("dominance", 0)
            if c_hits > 0:
                suggestions.append(f"贡献度分析：命中 {c_hits} 次，占比 {c_dominance*100:.2f}%")
            else:
                suggestions.append(f"贡献度分析：未被评测集命中，可能为低频文档")

        # 生命周期建议
        if lifecycle in ("draft", "needs_review"):
            suggestions.append(f"生命周期状态为 {lifecycle}，建议完成审阅后发布")
        elif not lifecycle:
            suggestions.append(f"生命周期状态未设置，建议设定")

        lines.append(f"## 冲突 #{i}: {title[:60]}")
        lines.append("")
        lines.append(f"| 字段 | 值 |")
        lines.append(f"|:---|---:|")
        lines.append(f"| 文件 | `{rel}` |")
        lines.append(f"| 域 | {domain} |")
        lines.append(f"| 类型 | {doc_type} |")
        lines.append(f"| 优先级 | {score:.1f} |")
        lines.append(f"| 冲突类型 | {conflict_type} |")
        lines.append(f"| 命中次数 | {hit_cnt} |")
        lines.append(f"| 生命周期 | {lifecycle or '未设置'} |")
        lines.append("")

        lines.append("### 建议")
        for s in suggestions:
            lines.append(f"- {s}")
        lines.append("")

        # 原文摘要
        content = load_file_content(rel)
        if content:
            summary = _get_summary(content["text"])
            lines.append("### 内容摘要")
            lines.append(f"```\n{summary}\n```")
            lines.append("")

        # 关联文档
        relates = content["fm"].get("relates", "") if content else ""
        if relates:
            if isinstance(relates, list):
                lines.append(f"**关联文档**: {', '.join(relates[:5])}")
            elif isinstance(relates, str) and relates.strip():
                lines.append(f"**关联文档**: {relates}")
            lines.append("")

        lines.append("---")
        lines.append("")
        log_result("PROPOSAL", f"#{i}: {rel} (score={score:.1f})")

    lines.append("")
    lines.append("*自动生成 | WinClaw v1.4 Phase 3b conflict_resolver | 不修改原文件*")

    path.write_text("\n".join(lines), encoding="utf-8")
    return filename, len(items)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--only-p0", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()

    print("[resolver] 加载优先级排序数据...")
    prioritized = load_latest_prioritization()
    if not prioritized:
        print("[resolver] 错误：找不到 prioritization_raw_*.json")
        return
    log_result("INIT", f"加载 {len(prioritized)} 个冲突项")

    print("[resolver] 加载贡献度数据...")
    contrib = load_contribution()
    log_result("INIT", f"加载 {len(contrib)} 个贡献度条目")

    if args.quick:
        limit = 5
    else:
        limit = args.limit

    only_p0 = args.only_p0

    print("[resolver] 生成修复提案...")
    filename, count = generate_fix_proposal(prioritized, contrib, only_p0=only_p0, limit=limit)
    path = STAGING / filename

    log_result("DONE", f"已生成 {count} 个冲突修复提案: {path}")

    print(f"\n[resolver] OK")
    print(f"  提案数: {count}")
    print(f"  文件: {path}")


if __name__ == "__main__":
    main()
