#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dashboard_renderer.py — WinClaw v1.4 知识库健康仪表盘生成器
读取 _metrics/ 下的各项检测数据，汇总为可读的 Markdown 仪表盘。

用法:
  uv run python dashboard_renderer.py                # 生成仪表盘到 outputs/health/
  uv run python dashboard_renderer.py --stdout        # 直接输出到终端
"""

import os
import re
import json
import yaml
from datetime import datetime
from pathlib import Path

# === 配置 ===
APPROVED_ROOT = Path(r"C:\WinClaw_Vault\_approved")
STAGING_ROOT = Path(r"C:\WinClaw_Vault\_staging")
METRICS_ROOT = Path(r"C:\WinClaw_Vault\_metrics")
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\outputs\health")
BACKUP_DIR = Path(r"C:\WinClaw_Vault\_archive")

FRONTMATTER_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)


def parse_frontmatter(fpath):
    try:
        text = fpath.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(text)
        if not m:
            return None, text
        fm = yaml.safe_load(m.group(1))
        return fm or {}, text
    except Exception as e:
        return None, ""


def count_files(root, ext=".md", exclude_archive=True):
    files = list(root.rglob(f"*{ext}"))
    if exclude_archive:
        parts_lower = {p.lower() for p in root.parts}
        files = [f for f in files if not any("_archive" in p.lower() for p in f.parts)
                 and "_archive" not in str(f).lower()]
    return files


def compute_frontmatter_stats(files):
    """计算 frontmatter 各字段覆盖率和最新值"""
    counts = {}
    latest = {}

    for fpath in files:
        fm, _ = parse_frontmatter(fpath)
        if not fm:
            continue
        # M1 字段
        for field in ["id", "title", "type", "status", "version", "effective_date",
                       "trust_level", "lifecycle_state", "epistemic_type",
                       "confidence", "expiry_date", "superseded_by", "has_conflict"]:
            if field in fm:
                counts[field] = counts.get(field, 0) + 1

        # 追踪最新的 updated
        updated = fm.get("updated")
        if updated:
            try:
                d = datetime.strptime(str(updated)[:10], "%Y-%m-%d")
                if field not in latest or d > latest.get(field, datetime.min):
                    latest[field] = d
            except (ValueError, TypeError):
                pass

    total = len(files)
    stats = {}
    for field in ["id", "title", "type", "status", "version", "effective_date",
                   "trust_level", "lifecycle_state", "epistemic_type",
                   "confidence", "expiry_date", "superseded_by", "has_conflict"]:
        n = counts.get(field, 0)
        stats[field] = {"count": n, "pct": round(n / total * 100, 1) if total else 0}
    return stats, total


def scan_backup_size():
    """统计 _archive/ 备份占用"""
    total_size = 0
    total_files = 0
    if BACKUP_DIR.exists():
        for f in BACKUP_DIR.rglob("*"):
            if f.is_file():
                total_size += f.stat().st_size
                total_files += 1
    return total_files, total_size


def scan_recent_activity(output_dir, days=7):
    """统计近期活动文件数"""
    cutoff = datetime.now().timestamp() - days * 86400
    recent = 0
    for f in output_dir.rglob("*.md"):
        if f.stat().st_mtime > cutoff:
            recent += 1
    return recent


def build_dashboard():
    """构建完整的仪表盘内容"""
    lines = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # === Header ===
    lines.append("# 🏗️ WinClaw 知识库健康仪表盘")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**v1.4 Phase 1** — 智能生态系统")
    lines.append("")

    # === Section 1: 文件概览 ===
    lines.append("## 📊 文件概览")
    approved = count_files(APPROVED_ROOT)
    staging = count_files(STAGING_ROOT)
    total = len(approved)
    lines.append(f"| 区域 | 文件数 |")
    lines.append(f"|:---|:---:|")
    lines.append(f"| `_approved/` | {len(approved)} |")
    lines.append(f"| `_staging/` | {len(staging)} |")
    lines.append(f"| **总计** | {total} |")
    lines.append("")

    # === Section 2: Frontmatter 覆盖率 ===
    lines.append("## 📋 Frontmatter 覆盖率")
    stats, total_count = compute_frontmatter_stats(approved)
    lines.append(f"| 字段 | 已覆盖 | 覆盖率 |")
    lines.append(f"|:---|:---:|:---:|")
    for field, s in stats.items():
        pct = s["pct"]
        bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
        lines.append(f"| `{field}` | {s['count']}/{total_count} | {pct}% {bar} |")
    lines.append("")

    # === Section 3: v1.4 新字段 ===
    lines.append("## 🆕 v1.4 新字段就绪度")
    v14_fields = ["lifecycle_state", "epistemic_type", "confidence", "expiry_date",
                   "superseded_by", "has_conflict"]
    for f in v14_fields:
        s = stats.get(f, {"count": 0, "pct": 0.0})
        status = "✅ 待批量填充" if s["pct"] == 0 else f"{s['pct']}%"
        lines.append(f"- **`{f}`**: {status} ({s['count']}/{total_count})")
    lines.append("")

    # === Section 4: 冲突检测概况 ===
    lines.append("## ⚠️ 冲突检测概况")
    conflict_dirs = list(METRICS_ROOT.rglob("*conflict*"))
    recent_reports = 0
    if METRICS_ROOT.exists():
        for f in METRICS_ROOT.rglob("*.md"):
            if "conflict" in f.stem.lower():
                recent_reports += 1
    lines.append(f"- 历史冲突报告数: {recent_reports}")
    lines.append(f"- `_metrics/conflicts/`: {'存在 ✅' if (METRICS_ROOT / 'conflicts').exists() else '待初始化'}")
    lines.append("")

    # === Section 5: 备份与存储 ===
    lines.append("## 💾 备份与存储")
    backup_files, backup_size = scan_backup_size()
    size_mb = round(backup_size / 1024 / 1024, 2)
    lines.append(f"- `_archive/` 备份文件: {backup_files} 个")
    lines.append(f"- 占用空间: {size_mb} MB")
    lines.append("")

    # === Section 6: 健康建议 ===
    lines.append("## 🩺 健康建议")
    suggestions = []

    # lifecycle_state
    ls = stats.get("lifecycle_state", {"pct": 0})
    if ls["pct"] < 1:
        suggestions.append("- 🔴 **生命周期状态**: 0% 覆盖。需运行批量写入脚本填充 `lifecycle_state: published`")

    # epistemic_type
    et = stats.get("epistemic_type", {"pct": 0})
    if et["pct"] < 1:
        suggestions.append("- 🟡 **认知类型**: 0% 覆盖。建议分批标记 `epistemic_type: fact`")

    # confidence
    cf = stats.get("confidence", {"pct": 0})
    if cf["pct"] < 1:
        suggestions.append("- 🟡 **置信度**: 0% 覆盖。可设为 `confidence: 1.0` 作为基线")

    # expiry_date
    ed = stats.get("expiry_date", {"pct": 0})
    if ed["pct"] < 1:
        suggestions.append("- 🟡 **过期日期**: 0% 覆盖。建议为 reg/rule/template 类型设默认有效期")

    if not suggestions:
        suggestions.append("- ✅ 所有指标正常。")

    lines.extend(suggestions)
    lines.append("")

    # === Footer ===
    lines.append("---")
    lines.append(f"_WinClaw v1.4 Phase 1 · 仪表盘自动生成_")
    lines.append("")

    return "\n".join(lines), stats, total_count


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.4 仪表盘生成器")
    parser.add_argument("--stdout", action="store_true", help="输出到终端而非文件")
    args = parser.parse_args()

    content, stats, total = build_dashboard()

    if args.stdout:
        print(content)
    else:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        outpath = OUTPUT_DIR / f"dashboard_{ts}.md"
        # 同时保持一份最新版
        latest_path = OUTPUT_DIR / "dashboard_latest.md"
        outpath.write_text(content, encoding="utf-8")
        latest_path.write_text(content, encoding="utf-8")
        print(f"[dashboard] 仪表盘已保存: {outpath}")
        print(f"[dashboard] 最新版同步: {latest_path}")
        print(f"\n摘要: {total} 个文件, {sum(1 for s in stats.values() if s['pct'] > 0)} 个字段有数据")


if __name__ == "__main__":
    main()
