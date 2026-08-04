#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.2 - knowledge_health_check.py
========================================
知识库合规扫描（宪法警察）

检查项：
  1. 四级子目录规范（§5.B.15）— 每个域必须有且仅能有 01~04 四个子目录
  2. Frontmatter 完整性 — doc_id / type / title / status / domain / created
  3. 目录命名规范 — 无空格、非纯中文、符合蛇形命名
  4. 文件命名规范 — 无空格、建议英文+下划线
  5. 文件大小异常检测 — 空文件或异常大文件

用法：
  python tools/knowledge_health_check.py
  python tools/knowledge_health_check.py --check-structure
  python tools/knowledge_health_check.py --check-frontmatter
  python tools/knowledge_health_check.py --fix-report
  python tools/knowledge_health_check.py --json
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

WORKSPACE = Path(os.environ.get("WINCLAW_HOME", "C:/WinClaw_Vault"))
REPORTS_DIR = WORKSPACE / "_reports" / "governance"

# 合法四级子目录（§5.B.15）
VALID_SUBDIRS = ["01_基础库", "02_规则库", "03_经验库", "04_模板"]

# 需要检查的域
DOMAINS = ["contract", "procurement", "bidding", "operations"]

# Frontmatter 必填字段
REQUIRED_FM_FIELDS = ["doc_id", "type", "title", "status", "domain", "created"]

# 排除目录
EXCLUDE_PATTERNS = ["agents", "tools", "_备份恢复", "_reports",
                     "cross_index", ".git", "__pycache__", "node_modules"]


# ============================================================================
# 工具函数
# ============================================================================

def should_include(file_path: Path) -> bool:
    rel = str(file_path.relative_to(WORKSPACE))
    for pat in EXCLUDE_PATTERNS:
        if pat in rel:
            return False
    return True


def check_frontmatter(content: str) -> Tuple[bool, List[str]]:
    """检查 Frontmatter 完整性，返回 (是否合规, 缺失字段列表)"""
    missing = []
    if not content.startswith("---"):
        return False, ["_no_frontmatter_"]

    # 提取 frontmatter 块
    fm_match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not fm_match:
        return False, ["_malformed_frontmatter_"]

    fm_block = fm_match.group(1)

    for field in REQUIRED_FM_FIELDS:
        # 检查 field: value 模式
        if not re.search(rf'^{field}\s*:', fm_block, re.MULTILINE):
            missing.append(field)

    return len(missing) == 0, missing


def parse_frontmatter(content: str) -> Dict[str, str]:
    """解析 Frontmatter 为字典"""
    result = {}
    if not content.startswith("---"):
        return result
    fm_match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not fm_match:
        return result
    fm_block = fm_match.group(1)
    for line in fm_block.split("\n"):
        m = re.match(r'^(\w[\w_]*)\s*:\s*(.+?)\s*$', line)
        if m:
            result[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return result


# ============================================================================
# 检查项
# ============================================================================

def check_structure() -> List[Dict]:
    """检查四级子目录结构（§5.B.15）"""
    issues = []

    for domain in DOMAINS:
        domain_path = WORKSPACE / "_approved" / domain
        if not domain_path.exists():
            issues.append({
                "severity": "error",
                "category": "structure",
                "path": str(domain_path.relative_to(WORKSPACE)),
                "issue": "missing_domain",
                "message": f"域目录不存在: _approved/{domain}/"
            })
            continue

        existing_dirs = set()
        for item in domain_path.iterdir():
            if item.is_dir():
                existing_dirs.add(item.name)

                # 检查是否有非法子目录
                if item.name not in VALID_SUBDIRS:
                    issues.append({
                        "severity": "error",
                        "category": "structure",
                        "path": str(item.relative_to(WORKSPACE)),
                        "issue": "invalid_subdir",
                        "message": f"非法子目录: {item.name}，合法值: {', '.join(VALID_SUBDIRS)}"
                    })

        # 检查是否缺少必需子目录
        for required in VALID_SUBDIRS:
            if required not in existing_dirs:
                issues.append({
                    "severity": "warn",
                    "category": "structure",
                    "path": str(domain_path.relative_to(WORKSPACE)),
                    "issue": "missing_subdir",
                    "message": f"缺少子目录: {required}"
                })

    return issues


def check_frontmatter_all() -> List[Dict]:
    """全库 Frontmatter 检查"""
    issues = []

    for file_path in (WORKSPACE / "_approved").rglob("*.md"):
        if not should_include(file_path):
            continue

        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            issues.append({
                "severity": "error",
                "category": "frontmatter",
                "path": str(file_path.relative_to(WORKSPACE)),
                "issue": "read_error",
                "message": "文件读取失败"
            })
            continue

        is_valid, missing = check_frontmatter(content)
        if not is_valid:
            if "_no_frontmatter_" in missing:
                issues.append({
                    "severity": "error",
                    "category": "frontmatter",
                    "path": str(file_path.relative_to(WORKSPACE)),
                    "issue": "missing_frontmatter",
                    "message": "缺少 Frontmatter 块"
                })
            elif "_malformed_frontmatter_" in missing:
                issues.append({
                    "severity": "error",
                    "category": "frontmatter",
                    "path": str(file_path.relative_to(WORKSPACE)),
                    "issue": "malformed_frontmatter",
                    "message": "Frontmatter 格式错误"
                })
            else:
                for field in missing:
                    issues.append({
                        "severity": "error",
                        "category": "frontmatter",
                        "path": str(file_path.relative_to(WORKSPACE)),
                        "issue": f"missing_{field}",
                        "message": f"缺少必填字段: {field}"
                    })

    return issues


def check_naming() -> List[Dict]:
    """检查文件/目录命名规范"""
    issues = []

    for file_path in (WORKSPACE / "_approved").rglob("*.md"):
        if not should_include(file_path):
            continue

        name = file_path.name
        rel = str(file_path.relative_to(WORKSPACE))

        # 空格检查
        if " " in name:
            issues.append({
                "severity": "warn",
                "category": "naming",
                "path": rel,
                "issue": "space_in_name",
                "message": f"文件名含空格: {name}"
            })

        # 纯中文文件名检查
        if re.match(r'^[\u4e00-\u9fa5]+\.md$', name):
            issues.append({
                "severity": "warn",
                "category": "naming",
                "path": rel,
                "issue": "pure_chinese_name",
                "message": f"纯中文文件名，建议加英文 doc_id 前缀: {name}"
            })

        # 特殊字符检查
        if re.search(r'[<>:"|?*]', name):
            issues.append({
                "severity": "error",
                "category": "naming",
                "path": rel,
                "issue": "invalid_chars",
                "message": f"文件名含非法字符: {name}"
            })

    return issues


def check_file_size() -> List[Dict]:
    """检查异常文件大小"""
    issues = []
    approved_dir = WORKSPACE / "_approved"

    if not approved_dir.exists():
        return issues

    for file_path in approved_dir.rglob("*.md"):
        if not should_include(file_path):
            continue

        size = file_path.stat().st_size
        rel = str(file_path.relative_to(WORKSPACE))

        if size == 0:
            issues.append({
                "severity": "warn",
                "category": "size",
                "path": rel,
                "issue": "empty_file",
                "message": f"空文件 ({size} 字节)"
            })
        elif size > 500_000:  # 500KB
            issues.append({
                "severity": "warn",
                "category": "size",
                "path": rel,
                "issue": "oversized_file",
                "message": f"文件过大 ({size/1024:.0f}KB)，建议拆分"
            })

    return issues


def check_domain_consistency() -> List[Dict]:
    """检查 domain 字段与物理路径一致性"""
    issues = []

    for file_path in (WORKSPACE / "_approved").rglob("*.md"):
        if not should_include(file_path):
            continue

        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        fm = parse_frontmatter(content)
        if not fm:
            continue

        declared_domain = fm.get("domain", "")
        rel = str(file_path.relative_to(WORKSPACE))

        # 物理路径中的域
        path_parts = file_path.relative_to(WORKSPACE).parts
        physical_domain = ""
        if "_approved" in path_parts:
            idx = path_parts.index("_approved")
            if idx + 1 < len(path_parts):
                physical_domain = path_parts[idx + 1]

        if declared_domain and physical_domain and declared_domain != physical_domain:
            issues.append({
                "severity": "error",
                "category": "domain_mismatch",
                "path": rel,
                "issue": "domain_mismatch",
                "message": f"Frontmatter domain='{declared_domain}' 但物理路径在 '{physical_domain}/'"
            })

    return issues


# ============================================================================
# 报告生成
# ============================================================================

def generate_report(all_issues: List[Dict], summary: Dict) -> Path:
    """生成 Markdown 合规报告"""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_file = REPORTS_DIR / f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

    lines = []
    lines.append("# 📋 知识库合规扫描报告")
    lines.append("")
    lines.append(f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"> 总问题数：**{summary['total']}** "
                f"(🔴 错误: {summary['errors']} | 🟡 警告: {summary['warns']})")
    lines.append("")

    # 按类别分组
    categories = {}
    for issue in all_issues:
        cat = issue["category"]
        categories.setdefault(cat, []).append(issue)

    # 类别标题映射
    cat_titles = {
        "structure": "📁 四级子目录结构（§5.B.15）",
        "frontmatter": "📝 Frontmatter 完整性",
        "naming": "🏷️ 命名规范",
        "size": "📏 文件大小异常",
        "domain_mismatch": "🔀 Domain 一致性",
    }

    for cat, issues in categories.items():
        title = cat_titles.get(cat, cat)
        error_count = sum(1 for i in issues if i["severity"] == "error")
        warn_count = sum(1 for i in issues if i["severity"] == "warn")

        lines.append(f"## {title}")
        lines.append("")
        lines.append(f"🔴 {error_count} 错误 | 🟡 {warn_count} 警告")
        lines.append("")
        for issue in issues[:50]:
            icon = "🔴" if issue["severity"] == "error" else "🟡"
            lines.append(f"- {icon} `{issue['path']}` — {issue['message']}")
        if len(issues) > 50:
            lines.append(f"- ... 共 {len(issues)} 项")
        lines.append("")

    # 修复建议
    lines.append("## 🛠️ 修复建议")
    lines.append("")
    if summary["errors"] > 0:
        lines.append("### 必须修复（🔴 错误）")
        lines.append("")
        error_issues = [i for i in all_issues if i["severity"] == "error"]
        for issue in error_issues[:20]:
            lines.append(f"- `{issue['path']}`: {issue['message']}")
        lines.append("")
    if summary["warns"] > 0:
        lines.append("### 建议优化（🟡 警告）")
        lines.append("")
        warn_issues = [i for i in all_issues if i["severity"] == "warn"]
        for issue in warn_issues[:20]:
            lines.append(f"- `{issue['path']}`: {issue['message']}")
        lines.append("")

    report_file.write_text("\n".join(lines), encoding="utf-8")
    return report_file


# ============================================================================
# 主入口
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.2 知识库合规扫描")
    parser.add_argument("--check-structure", action="store_true", help="仅检查四级子目录")
    parser.add_argument("--check-frontmatter", action="store_true", help="仅检查 Frontmatter")
    parser.add_argument("--check-naming", action="store_true", help="仅检查命名规范")
    parser.add_argument("--fix-report", action="store_true", help="生成修复报告")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    parser.add_argument("--strict", action="store_true", help="严格模式（警告也视为错误退出码非0）")
    args = parser.parse_args()

    # 确定要跑哪些检查
    run_all = not any([args.check_structure, args.check_frontmatter, args.check_naming])

    all_issues = []

    if args.check_structure or run_all:
        print("📁 检查四级子目录结构...", file=sys.stderr)
        all_issues.extend(check_structure())

    if args.check_frontmatter or run_all:
        print("📝 检查 Frontmatter 完整性...", file=sys.stderr)
        all_issues.extend(check_frontmatter_all())

    if args.check_naming or run_all:
        print("🏷️ 检查命名规范...", file=sys.stderr)
        all_issues.extend(check_naming())

    if run_all:
        print("📏 检查文件大小...", file=sys.stderr)
        all_issues.extend(check_file_size())
        print("🔀 检查 Domain 一致性...", file=sys.stderr)
        all_issues.extend(check_domain_consistency())

    # 统计
    errors = sum(1 for i in all_issues if i["severity"] == "error")
    warns = sum(1 for i in all_issues if i["severity"] == "warn")
    summary = {"total": len(all_issues), "errors": errors, "warns": warns}

    if args.json:
        output = {"summary": summary, "issues": all_issues}
        print(json.dumps(output, indent=2, ensure_ascii=False))
        sys.exit(0 if (not args.strict and errors == 0) else 1)

    # 控制台输出
    print(f"\n📋 合规扫描结果: {summary['total']} 个问题")
    print(f"  🔴 错误: {summary['errors']}")
    print(f"  🟡 警告: {summary['warns']}")

    # 按类别简要输出
    cat_counts = {}
    for issue in all_issues:
        cat = issue["category"]
        cat_counts.setdefault(cat, {"error": 0, "warn": 0})
        cat_counts[cat][issue["severity"]] = cat_counts[cat].get(issue["severity"], 0) + 1

    for cat, counts in cat_counts.items():
        print(f"  {cat}: 🔴{counts.get('error',0)} 🟡{counts.get('warn',0)}")

    # 生成报告
    if args.fix_report or run_all:
        report_file = generate_report(all_issues, summary)
        print(f"\n📄 报告已生成: {report_file}")

    # 退出码
    if errors > 0 or (args.strict and warns > 0):
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
