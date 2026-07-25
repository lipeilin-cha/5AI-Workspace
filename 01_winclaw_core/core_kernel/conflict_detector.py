#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
conflict_detector.py — WinClaw v1.4 冲突检测占位脚本
§2.1.10 冲突检测与解决的轻量实现。
检测 4 类冲突：语义、结构、时序、事实。
入库后触发（见 §4.2.4），仅检测与报告，v1.4 不做自动仲裁。

用法:
  uv run python conflict_detector.py                     # 扫描 _approved/ 全部文件
  uv run python conflict_detector.py --file <path>       # 单文件增量扫描
  uv run python conflict_detector.py --report            # 生成冲突报告到 _metrics/conflicts/
"""

import os
import re
import json
import yaml
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

# === 配置 ===
APPROVED_ROOT = Path(r"C:\WinClaw_Vault\_approved")
CONFLICT_REPORT_DIR = Path(r"C:\WinClaw_Vault\_metrics\conflicts")
FRONTMATTER_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)

# 冲突类型定义
CONFLICT_TYPES = {
    "semantic": "语义冲突 — 两份知识对同一问题给出矛盾结论",
    "structural": "结构冲突 — 新旧知识尝试占用同一 ID",
    "temporal": "时序冲突 — 新知识生效日期早于旧知识",
    "factual": "事实冲突 — 引用同一来源但得出不同结论",
}


def parse_frontmatter(fpath):
    """读取文件 YAML frontmatter"""
    try:
        text = fpath.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(text)
        if not m:
            return None, text
        fm = yaml.safe_load(m.group(1))
        return fm or {}, text
    except Exception as e:
        return None, ""


def scan_all_files():
    """扫描 _approved/ 下所有 .md 文件"""
    files = list(APPROVED_ROOT.rglob("*.md"))
    # 排除 _archive/
    files = [f for f in files if "_archive" not in f.parts]
    return files


def detect_id_conflicts(files):
    """检测结构冲突：ID 重复"""
    id_map = {}
    conflicts = []
    for fpath in files:
        fm, _ = parse_frontmatter(fpath)
        if fm and "id" in fm:
            fid = fm["id"]
            if fid in id_map:
                conflicts.append({
                    "type": "structural",
                    "id": fid,
                    "files": [str(id_map[fid]), str(fpath)],
                    "severity": "HIGH",
                })
            else:
                id_map[fid] = fpath
    return conflicts


def detect_temporal_conflicts(files):
    """检测时序冲突：effective_date 早于 created 日期"""
    conflicts = []
    for fpath in files:
        fm, _ = parse_frontmatter(fpath)
        if not fm:
            continue
        created = fm.get("created")
        effective = fm.get("effective_date")
        if created and effective:
            try:
                c = datetime.strptime(str(created), "%Y-%m-%d")
                e = datetime.strptime(str(effective), "%Y-%m-%d")
                if e < c:
                    conflicts.append({
                        "type": "temporal",
                        "file": str(fpath),
                        "created": created,
                        "effective_date": effective,
                        "severity": "MEDIUM",
                    })
            except (ValueError, TypeError):
                pass
    return conflicts


def detect_orphan_conflicts(files):
    """语义冲突检测（占位）：检查 relates 字段是否存在但指向不存在的 ID"""
    all_ids = set()
    id_map = {}
    for fpath in files:
        fm, _ = parse_frontmatter(fpath)
        if fm and "id" in fm:
            all_ids.add(fm["id"])
            id_map[fm["id"]] = fpath

    conflicts = []
    for fpath in files:
        fm, _ = parse_frontmatter(fpath)
        if not fm or "relates" not in fm:
            continue
        relates = fm["relates"]
        if isinstance(relates, list):
            for ref in relates:
                if ref and ref not in all_ids:
                    conflicts.append({
                        "type": "factual" if "semantic" not in str(ref) else "semantic",
                        "file": str(fpath),
                        "broken_relates": ref,
                        "severity": "LOW",
                    })
    return conflicts


def generate_report(all_conflicts):
    """生成冲突检测报告"""
    report_lines = [
        "# 冲突检测报告",
        f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]

    if not all_conflicts:
        report_lines.append("✅ 未检测到任何冲突。")
        return "\n".join(report_lines) + "\n"

    by_type = {}
    for c in all_conflicts:
        ct = c["type"]
        if ct not in by_type:
            by_type[ct] = []
        by_type[ct].append(c)

    for ctype, clist in by_type.items():
        label = CONFLICT_TYPES.get(ctype, ctype)
        report_lines.append(f"## {label}（{len(clist)} 个）")
        for c in clist:
            report_lines.append(f"- [{c['severity']}] 文件: {c.get('file', c.get('files', 'N/A'))}")
            if "id" in c:
                report_lines.append(f"  ID: {c['id']}")
            if "broken_relates" in c:
                report_lines.append(f"  断链关联: {c['broken_relates']}")
        report_lines.append("")

    summary = f"\n---\n总计 {len(all_conflicts)} 个冲突 | 类型分布: " + \
              " | ".join(f"{ct}({len(cl)})" for ct, cl in by_type.items())
    report_lines.append(summary)
    report_lines.append("")

    return "\n".join(report_lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.4 冲突检测")
    parser.add_argument("--file", help="单文件路径（增量扫描）")
    parser.add_argument("--report", action="store_true", help="生成报告到 _metrics/conflicts/")
    args = parser.parse_args()

    CONFLICT_REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if args.file:
        files = [Path(args.file)]
    else:
        files = scan_all_files()

    print(f"[conflict_detector] 扫描 {len(files)} 个文件...")

    all_conflicts = []
    all_conflicts += detect_id_conflicts(files)
    all_conflicts += detect_temporal_conflicts(files)
    all_conflicts += detect_orphan_conflicts(files)

    print(f"[conflict_detector] 检测到 {len(all_conflicts)} 个冲突")

    if args.report or not args.file:
        report = generate_report(all_conflicts)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_name = f"conflict_report_{ts}.md"
        report_path = CONFLICT_REPORT_DIR / report_name
        report_path.write_text(report, encoding="utf-8")
        print(f"[conflict_detector] 报告已保存: {report_path}")

        # 按类型打印简要
        if all_conflicts:
            print(f"\n=== 冲突摘要 ===")
            for c in all_conflicts:
                print(f"  [{c['severity']}] {c['type']}: {str(c.get('file', c.get('files', '')))[:100]}")
    else:
        # 单文件模式，直接输出
        for c in all_conflicts:
            print(f"  [{c['severity']}] {c['type']}: {c}")


if __name__ == "__main__":
    main()
