#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.2 - health_scorer.py (Performance Optimized)
=====================================================
知识库健康度评分

指标（v2.2 优化版）：
  1. 断链率 (40%)  — 单次扫描 + 正向索引
  2. 孤岛率 (30%)  — 单次扫描 + 反向索引（O(N) 替代 O(N²)）
  3. 合规率 (30%)  — Frontmatter 字段完整性

评级：🟢 ≥85 / 🟡 70-84 / 🔴 <70

用法：
  python tools/health_scorer.py
  python tools/health_scorer.py --json
  python tools/health_scorer.py --report
  python tools/health_scorer.py --domain contract
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Set

# Windows 控制台编码兼容：避免 emoji/特殊字符触发 GBK UnicodeEncodeError
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WORKSPACE = Path(os.environ.get("WINCLAW_HOME", "C:/WinClaw_Vault"))
REPORTS_DIR = WORKSPACE / "_reports" / "governance"

# 合规检查所需字段
REQUIRED_FRONTMATTER_FIELDS = ["doc_id", "type", "title", "status", "domain", "created"]

# 扫描排除目录
EXCLUDE_PATTERNS = ["tools", "_备份恢复", "_reports", "cross_index",
                     ".git", "__pycache__", "node_modules", ".venv",
                     "_staging", "_archive", "_temp", "_metrics", "_logs", "logs",
                     "_backup", "winclaw-sys-fs", "_resources", "01_raw_inbox",
                     "extensions", "docs", "evolved_rules", "wiki", "_tests",
                     ".learnings", ".githooks", "memory", "其他工作文件"]


def should_include(file_path: Path) -> bool:
    """判断是否应纳入统计"""
    rel = str(file_path.relative_to(WORKSPACE))
    for pat in EXCLUDE_PATTERNS:
        if pat in rel:
            return False
    return True


def scan_all() -> Dict[str, Any]:
    """
    单次全库扫描，同时构建正向索引和反向索引。
    复杂度 O(N)，替代原来的 O(N²) 双重循环。
    """
    stats = {
        "total_files": 0,
        "compliant_files": 0,
        "total_links": 0,
        "broken_links": 0,
        "files_without_incoming": 0,  # 孤儿数
        "incoming_index": {},    # stem -> 入链计数
        "outgoing_index": {},    # stem -> 出链计数
        "frontmatter_issues": [],  # 不合规文件列表
    }

    approved_dir = WORKSPACE / "_approved"
    governance_dir = WORKSPACE / "_governance"
    agents_dir = WORKSPACE / "01_winclaw_core" / "agents"

    # 先收集所有有效文件的 stem 集合（用于断链判断）
    all_valid_stems = set()

    scan_roots = [approved_dir, governance_dir, agents_dir]
    all_files = []
    for root in scan_roots:
        if not root.exists():
            continue
        for f in root.rglob("*.md"):
            if not should_include(f):
                continue
            all_files.append(f)
            all_valid_stems.add(f.stem)

    # 根目录系统文件
    root_system_files = ["SOUL.md", "AGENTS.md", "TOOLS.md", "USER.md", "IDENTITY.md",
                         "MEMORY.md", "PERSONAS.md", "README.md", "CHANGELOG.md"]
    for name in root_system_files:
        p = WORKSPACE / name
        if p.exists():
            all_files.append(p)
            all_valid_stems.add(p.stem)

    stats["total_files"] = len(all_files)

    # 第一遍扫描：内容分析 + 正向/反向索引
    for file_path in all_files:
        stem = file_path.stem
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        # ---- 合规检查 ----
        fm_compliant = True
        if not content.startswith("---"):
            fm_compliant = False
            stats["frontmatter_issues"].append({
                "path": str(file_path.relative_to(WORKSPACE)),
                "issue": "missing_frontmatter"
            })
        else:
            for field in REQUIRED_FRONTMATTER_FIELDS:
                if field not in content[:500]:
                    fm_compliant = False
                    stats["frontmatter_issues"].append({
                        "path": str(file_path.relative_to(WORKSPACE)),
                        "issue": f"missing_{field}"
                    })
                    break

        if fm_compliant:
            stats["compliant_files"] += 1

        # ---- 链接提取（复用 link_validator_v2 口径：代码块/模板占位豁免）----
        try:
            sys.path.insert(0, str(WORKSPACE / "tools"))
            from link_validator_v2 import extract_wikilinks, classify_link
        except Exception:
            from tools.link_validator_v2 import extract_wikilinks, classify_link
        links = extract_wikilinks(content)
        stats["total_links"] += len(links)

        # 记录出链
        stats["outgoing_index"][stem] = len(links)

        for link_raw in links:
            link_type, target = classify_link(link_raw)

            # E 类：有意留白 / 模板占位 — 不计入断链
            if link_type == "E":
                continue

            # D 类：外部链接 — 不参与断链判断，但计入入链
            if link_type == "D":
                stats["incoming_index"][target] = stats["incoming_index"].get(target, 0) + 1
                continue

            # B 类命中（doc_id/文件系统）— 计入入链
            if link_type == "B" and target:
                tgt_stem = Path(target).stem
                stats["incoming_index"][tgt_stem] = stats["incoming_index"].get(tgt_stem, 0) + 1
                continue

            # A 类真断链
            if link_type == "A":
                stats["broken_links"] += 1

    # ---- 孤儿统计（反向索引中计数为 0 的文件）----
    # 豁免类别：天然无入链需求的运行负载/归档/在建文件，不计入孤儿
    def is_runtime_exempt(file_path: Path) -> bool:
        rel = file_path.relative_to(WORKSPACE).as_posix()
        # 子智能体运行时文件（AGENTS_common/IDENTITY/USER/MEMORY 等）
        if rel.startswith("01_winclaw_core/agents/"):
            return True
        # Obsidian 模板
        if rel.startswith(".obsidian/Templates"):
            return True
        # 根目录系统文件（被 OpenClaw 加载，非知识文档）
        root_system = {"SOUL.md", "AGENTS.md", "TOOLS.md", "USER.md", "IDENTITY.md",
                       "MEMORY.md", "PERSONAS.md", "README.md", "CHANGELOG.md",
                       "EVENTS.md", "MOMENTS.md", "HEARTBEAT.md", "DREAMS.md"}
        if rel in root_system or ("" == rel and file_path.name in root_system):
            return True
        # 归档/在建类：非活跃知识，不要求入链
        if "/白皮书管理/" in rel or "/02_过时/" in rel or "/03_暂未使用/" in rel:
            return True
        if rel.startswith("_approved/设计思想溯源/"):
            return True
        if rel.endswith("_ADR_TEMPLATE.md"):
            return True
        if "/ADR/draft/" in rel:
            return True
        if "/verification/" in rel:
            return True
        return False

    def has_island_tag(file_path: Path) -> bool:
        """intentional-island 标签识别：frontmatter tags 含 intentional-island"""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                head = f.read(2000)
        except Exception:
            return False
        if not head.lstrip().startswith("---"):
            return False
        end = head.find("---", 3)
        if end < 0:
            return False
        fm = head[3:end]
        return "intentional-island" in fm

    for file_path in all_files:
        stem = file_path.stem
        if is_runtime_exempt(file_path):
            continue
        # intentional-island：frontmatter tags 含 intentional-island → 有意留白不计孤儿
        if has_island_tag(file_path):
            continue
        incoming = stats["incoming_index"].get(stem, 0)
        if incoming == 0:
            stats["files_without_incoming"] += 1

    return stats


def calculate_score(stats: Dict) -> Dict[str, Any]:
    """计算健康度评分"""
    total_files = max(1, stats["total_files"])
    total_links = max(1, stats["total_links"])

    # 断链率 (40%)
    link_rate = 1 - (stats["broken_links"] / total_links)
    link_score = link_rate * 40

    # 孤岛率 (30%)
    orphan_rate = 1 - (stats["files_without_incoming"] / total_files)
    orphan_score = orphan_rate * 30

    # 合规率 (30%)
    compliance_rate = stats["compliant_files"] / total_files
    compliance_score = compliance_rate * 30

    total_score = link_score + orphan_score + compliance_score

    if total_score >= 85:
        rating, status = "🟢", "HEALTHY"
    elif total_score >= 70:
        rating, status = "🟡", "DEGRADED"
    else:
        rating, status = "🔴", "UNHEALTHY"

    return {
        "total_score": round(total_score, 2),
        "rating": rating,
        "status": status,
        "dimensions": {
            "link_rate": {
                "score": round(link_score, 2),
                "weight": 40,
                "value": round(link_rate * 100, 2),
                "broken": stats["broken_links"],
                "total": stats["total_links"],
            },
            "orphan_rate": {
                "score": round(orphan_score, 2),
                "weight": 30,
                "value": round(orphan_rate * 100, 2),
                "orphans": stats["files_without_incoming"],
                "total": stats["total_files"],
            },
            "compliance_rate": {
                "score": round(compliance_score, 2),
                "weight": 30,
                "value": round(compliance_rate * 100, 2),
                "compliant": stats["compliant_files"],
                "total": stats["total_files"],
            }
        },
        "raw": {
            "total_links": stats["total_links"],
            "broken_links": stats["broken_links"],
            "total_files": stats["total_files"],
            "orphan_files": stats["files_without_incoming"],
            "compliant_files": stats["compliant_files"],
            "frontmatter_issues": len(stats["frontmatter_issues"]),
        }
    }


def print_console(score: Dict):
    """控制台输出"""
    print("\n" + "=" * 55)
    print("📊 WinClaw 知识库健康度")
    print("=" * 55)
    print(f"  {score['rating']} 综合评分: {score['total_score']:.2f}/100")
    print(f"  状态: {score['status']}")
    print()
    print("  📈 各维度得分:")
    dims = score["dimensions"]
    print(f"    断链率:  {dims['link_rate']['score']:.2f}/40  (实际值: {dims['link_rate']['value']:.1f}%, 断链: {dims['link_rate']['broken']})")
    print(f"    孤岛率:  {dims['orphan_rate']['score']:.2f}/30  (实际值: {dims['orphan_rate']['value']:.1f}%, 孤儿: {dims['orphan_rate']['orphans']})")
    print(f"    合规率:  {dims['compliance_rate']['score']:.2f}/30  (实际值: {dims['compliance_rate']['value']:.1f}%, 合规: {dims['compliance_rate']['compliant']})")
    print()
    raw = score["raw"]
    print("  📋 原始数据:")
    print(f"    总链接: {raw['total_links']} | 断链: {raw['broken_links']}")
    print(f"    总文件: {raw['total_files']} | 孤儿: {raw['orphan_files']}")
    print(f"    合规: {raw['compliant_files']}/{raw['total_files']} (FM问题: {raw['frontmatter_issues']})")
    print("=" * 55)


def generate_report(score: Dict, stats: Dict) -> Path:
    """生成 Markdown 报告"""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_file = REPORTS_DIR / f"health_score_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

    lines = []
    lines.append("# 📊 知识库健康度报告")
    lines.append("")
    lines.append(f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"> 综合评分：**{score['total_score']:.2f}/100** {score['rating']}")
    lines.append(f"> 状态：**{score['status']}**")
    lines.append("")

    # 各维度
    lines.append("## 📈 各维度得分")
    lines.append("")
    dims = score["dimensions"]
    lines.append("| 维度 | 得分 | 权重 | 实际值 |")
    lines.append("|------|------|------|--------|")
    lines.append(f"| 断链率 | {dims['link_rate']['score']:.2f} | 40% | {dims['link_rate']['value']:.1f}% (断链 {dims['link_rate']['broken']}/{dims['link_rate']['total']}) |")
    lines.append(f"| 孤岛率 | {dims['orphan_rate']['score']:.2f} | 30% | {dims['orphan_rate']['value']:.1f}% (孤儿 {dims['orphan_rate']['orphans']}/{dims['orphan_rate']['total']}) |")
    lines.append(f"| 合规率 | {dims['compliance_rate']['score']:.2f} | 30% | {dims['compliance_rate']['value']:.1f}% ({dims['compliance_rate']['compliant']}/{dims['compliance_rate']['total']}) |")
    lines.append("")

    # Frontmatter 问题
    if stats["frontmatter_issues"]:
        lines.append("## ⚠️ Frontmatter 合规问题")
        lines.append("")
        for issue in stats["frontmatter_issues"][:30]:
            lines.append(f"- `{issue['path']}` — {issue['issue']}")
        if len(stats["frontmatter_issues"]) > 30:
            lines.append(f"- ... 共 {len(stats['frontmatter_issues'])} 项")
        lines.append("")

    # 达标建议
    lines.append("## 🎯 达标建议")
    lines.append("")
    if score["total_score"] < 85:
        if dims["link_rate"]["score"] < 32:
            lines.append("- **断链率高**：运行 `link_validator_v2.py --report` 获取断链清单并修复")
        if dims["orphan_rate"]["score"] < 24:
            lines.append("- **孤岛率高**：运行 `orphan_connector.py --recommend` 获取连接建议")
        if dims["compliance_rate"]["score"] < 24:
            lines.append("- **合规率低**：运行 `knowledge_health_check.py --fix-report` 获取修复清单")
    else:
        lines.append("- ✅ 所有指标达标，维持现状即可")
    lines.append("")

    report_file.write_text("\n".join(lines), encoding="utf-8")
    return report_file


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.2 健康度评分")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument("--report", action="store_true", help="生成 Markdown 报告")
    parser.add_argument("--domain", type=str, help="仅统计指定域（暂未实现，预留接口）")
    args = parser.parse_args()

    print("🔍 扫描知识库（单次 O(N) 扫描）...")
    stats = scan_all()
    print(f"   文件: {stats['total_files']} | 链接: {stats['total_links']} | 断链: {stats['broken_links']} | 孤儿: {stats['files_without_incoming']}")

    score = calculate_score(stats)

    if args.json:
        # 合并 stats 中的详细问题
        output = dict(score)
        output["details"] = {
            "frontmatter_issues": stats["frontmatter_issues"][:50]
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        sys.exit(0)

    print_console(score)

    if args.report:
        report_file = generate_report(score, stats)
        print(f"\n📄 报告已生成: {report_file}")


if __name__ == "__main__":
    main()
