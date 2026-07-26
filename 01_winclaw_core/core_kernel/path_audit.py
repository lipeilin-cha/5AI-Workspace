#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 4.0 — 路径迁移审计与净化
Steps 1-3: 先扫描报告，不修改

扫描范围:
  Step 1: config/, agents/ 下 .yaml/.json/.md 文件的旧路径引用
  Step 2: wiki/ 下所有 MOC/索引文件的 [[wikilink]] 与 [markdown](link) 断链
  Step 3: 与 Phase 3 的 377 孤岛做交叉比对
"""

import os, re, json, yaml
from datetime import datetime
from pathlib import Path

VAULT = Path(r"C:\WinClaw_Vault")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
WIKI = Path(r"C:\WinClaw_Vault\wiki")
APPROVED = Path(r"C:\WinClaw_Vault\_approved")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")

# 疑似旧路径的特征模式
OLD_PATH_PATTERNS = [
    r'D:\\[Oo]ld[_ ]?[Ww]ork[Ss]pace',
    r'D:\\[45][aAbB]?[_ ]?[Ww]orkspace',
    r'D:\\4bendiku',
    r'/home/[^/]+/old_vault',
    r'/home/[^/]+/vault',
    r'C:\\Users\\lipeilin\\[Oo]ld',
    r'C:\\[Oo]ld[_ ]?[Ww]orkspace',
    r'D:\\5AI',
    r'D:\\4bendiku',
    r'/mnt/[^/]+/vault',
    r'\\\\nas\\vault',
]

# 当前已知工作区的绝对路径前缀
CURRENT_PREFIX = re.escape(r'C:\WinClaw_Vault')
KNOWN_GOOD_PATHS = [r'C:\\WinClaw_Vault', r'./', r'../', r'.\\', r'..\\']

WIKILINK_RE = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')
MDLINK_RE = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')

# Phase 3 孤岛清单
ISLAND_NAMES = {
    "投标流程-制度法规桥接表-v1.0",
    "投标管理知识图谱MOC-v1.0",
    "合同审核-制度法规桥接表-v1.0",
    "合同管理知识图谱MOC-v1.0",
    "经营分析知识图谱MOC-v1.0",
    "采购管理知识图谱MOC-v1.0",
    "采购需求表",
    "采购价格基准库",
}

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)


def scan_config():
    """Step 1: 扫描 config/, agents/ 下的配置文件"""
    hits = []
    scan_dirs = [
        VAULT / "01_winclaw_core" / "config",
        VAULT / "01_winclaw_core" / "agents",
        VAULT / "01_winclaw_core" / "core_kernel",
        VAULT,
    ]
    exts = (".yaml", ".yml", ".json", ".md", ".py", ".ps1", ".toml", ".cfg")

    for sd in scan_dirs:
        if not sd.exists():
            continue
        print(f"[scan] 配置目录: {sd.relative_to(VAULT)}...", end=" ")
        count = 0
        for fpath in sd.rglob("*"):
            if fpath.suffix.lower() not in exts:
                continue
            try:
                rel = str(fpath.relative_to(VAULT))
                text = fpath.read_text(encoding="utf-8", errors="replace")
                for lineno, line in enumerate(text.split("\n"), 1):
                    for pat in OLD_PATH_PATTERNS:
                        m = re.search(pat, line)
                        if m:
                            snippet = line.strip()[:120]
                            hits.append({
                                "file": rel,
                                "line": lineno,
                                "old_path": m.group(),
                                "snippet": snippet,
                                "pattern": pat,
                            })
                            count += 1
                            break
            except Exception as e:
                print(f"  跳过 {fpath}: {e}")
        print(f"{count} 处旧路径")

    return hits


def scan_wikilinks():
    """Step 2: 扫描 wiki/ 目录下所有文件的 [[wikilink]] 与 [markdown](link)"""
    broken = []
    links_found = 0

    all_md_stems = {}
    for fpath in APPROVED.rglob("*.md"):
        try:
            rel = str(fpath.relative_to(APPROVED))
            stem = fpath.stem
            all_md_stems[stem] = str(fpath)
        except:
            continue

    # Also check wiki/ itself
    for fpath in WIKI.rglob("*.md"):
        try:
            rel = str(fpath.relative_to(VAULT))
            text = fpath.read_text(encoding="utf-8", errors="replace")

            # [[wikilinks]]
            for m in WIKILINK_RE.finditer(text):
                links_found += 1
                target = m.group(1).strip()
                # Skip URLs
                if target.startswith("http://") or target.startswith("https://"):
                    continue
                # Resolve: could be a relative path or just a filename
                target_stem = Path(target).stem  # remove extension if any

                # Check if exists in _approved/
                found = False
                for stem, full_path in all_md_stems.items():
                    if target_stem == stem or target_stem.replace(" ", "") == stem.replace(" ", ""):
                        found = True
                        break

                if not found:
                    broken.append({
                        "source": rel,
                        "link_type": "wikilink",
                        "target": target,
                        "target_stem": target_stem,
                        "line": text[:text.find(m.group())].count("\n") + 1,
                        "context": text[text.find(m.group())-30:text.find(m.group())+len(m.group())+30],
                    })

            # [markdown](links) - only check relative file paths
            for m in MDLINK_RE.finditer(text):
                link = m.group(2).strip()
                if link.startswith("http://") or link.startswith("https://"):
                    continue
                if link.startswith("#"):  # anchor only
                    continue
                links_found += 1

                # Check if the file exists relative to vault
                target_path = (fpath.parent / link).resolve()
                if not target_path.exists():
                    # Try as an absolute path
                    abs_check = Path(link)
                    if not abs_check.exists():
                        # Try removing extension and matching stem
                        target_stem = Path(link).stem
                        found = False
                        for stem, full_path in all_md_stems.items():
                            if target_stem == stem:
                                found = True
                                break
                        if not found:
                            broken.append({
                                "source": rel,
                                "link_type": "markdown",
                                "target": link,
                                "target_stem": Path(link).stem,
                                "line": text[:text.find(m.group())].count("\n") + 1,
                                "context": text[text.find(m.group())-30:text.find(m.group())+len(m.group())+30],
                            })
        except Exception as e:
            print(f"  跳过 {fpath}: {e}")

    return broken, links_found


def load_islands():
    """加载 Phase 3 孤岛列表"""
    forecaster_path = STAGING / "potential_conflicts_forecast.md"
    if not forecaster_path.exists():
        return []
    text = forecaster_path.read_text(encoding="utf-8")

    islands = []
    in_section = False
    for line in text.split("\n"):
        if "## 孤岛节点" in line:
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if in_section and line.startswith("|") and ":-" not in line and "孤岛" not in line and "Degree" not in line:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 4:
                fname = parts[3].strip()
                islands.append(fname)
    return islands


def main():
    print("=" * 60)
    print("Phase 4.0: 路径迁移审计与净化")
    print(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print()

    # ==================== Step 1: 配置扫描 ====================
    print("[Step 1/3] 扫描配置文件中的旧路径...")
    config_hits = scan_config()
    print(f"\n[Step 1] 结果: 发现 {len(config_hits)} 处旧路径引用")

    # ==================== Step 2: Wikilinks 扫描 ====================
    print("\n[Step 2/3] 扫描 wiki/ 目录下的链接...")
    broken_links, total_links = scan_wikilinks()
    print(f"\n[Step 2] 结果: 共 {total_links} 个链接, {len(broken_links)} 个断链")

    # ==================== Step 3: 交叉比对 ====================
    print("\n[Step 3/3] 交叉比对：断链 vs 377 孤岛...")
    islands = load_islands()
    print(f"[Step 3] 加载 Phase 3 孤岛: {len(islands)} 个")

    # 取孤岛名称的 stem
    island_stems = set()
    for name in islands:
        stem = Path(name).stem.replace(".md", "")
        island_stems.add(stem)

    # 取断链的 target_stem
    broken_stems = set()
    for b in broken_links:
        broken_stems.add(b["target_stem"])

    # 看孤岛中有多少由链接断链导致
    overlap = island_stems & broken_stems
    overlap_islands = [name for name in islands if Path(name).stem.replace(".md", "") in overlap]

    # 计算特定文件
    specific_overlap = {}
    for target in ["采购需求表", "采购价格基准库"]:
        if target in island_stems:
            specific_overlap[target] = target in broken_stems

    print(f"\n[Step 3] 交叉分析:")
    print(f"  孤岛总数: {len(islands)}")
    print(f"  被断链覆盖的孤岛: {len(overlap)}")
    print(f"  重叠比例: {len(overlap)/len(islands)*100:.1f}%" if islands else "  N/A")
    for target, in_broken in specific_overlap.items():
        print(f"  #{target}: {'是断链源' if in_broken else '非断链源'}")

    # ==================== 生成报告 ====================
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []

    lines.append("# Phase 4.0 路径迁移审计报告")
    lines.append(f"**生成时间**: {now}")
    lines.append("")
    lines.append("## Step 1: 配置文件旧路径扫描")
    lines.append("")
    if config_hits:
        lines.append(f"| 文件 | 行号 | 旧路径 | 上下文 |")
        lines.append(f"|:---|:---:|:---|:---|")
        for h in sorted(config_hits, key=lambda x: (x["file"], x["line"])):
            lines.append(f"| {h['file']} | {h['line']} | `{h['old_path']}` | `{h['snippet'][:80]}` |")
        lines.append("")
        lines.append(f"**共 {len(config_hits)} 处旧路径引用**")
    else:
        lines.append("**✅ 未发现旧路径引用**")
        lines.append("")
    lines.append("")

    lines.append("## Step 2: Wikilinks 断链扫描")
    lines.append("")
    lines.append(f"**扫描范围**: `wiki/` 目录下所有 .md 文件")
    lines.append(f"**总链接数**: {total_links}")
    lines.append(f"**断裂链接**: {len(broken_links)}")
    lines.append("")
    if broken_links:
        lines.append("### 断链清单")
        lines.append("")
        lines.append("| # | 源文件 | 类型 | 目标 | 疑似断链原因 |")
        lines.append("|:---:|:---|---:|:---|:---|")
        for i, b in enumerate(broken_links[:30], 1):
            source_stem = b["source"].replace("\\", "/").split("/")[-1][:30]
            reason = "目标文件不存在"
            lines.append(f"| {i} | {source_stem} | {b['link_type']} | {b['target'][:30]} | {reason} |")
        if len(broken_links) > 30:
            lines.append(f"| ... | 仅展示前 30 项 | | 共 {len(broken_links)} 项 |")
        lines.append("")

    lines.append("## Step 3: 孤岛交叉分析")
    lines.append("")
    lines.append(f"| 指标 | 数值 |")
    lines.append(f"|:---|---:|")
    lines.append(f"| Phase 3 孤岛总数 | {len(islands)} |")
    lines.append(f"| 被断链覆盖的孤岛 | {len(overlap)} |")
    pct = len(overlap)/len(islands)*100 if islands else 0
    lines.append(f"| 重叠比例 | {pct:.1f}% |")
    lines.append("")

    if overlap_islands:
        lines.append("### 断链导致的孤岛")
        lines.append("")
        for name in overlap_islands[:15]:
            lines.append(f"- {name}")
        if len(overlap_islands) > 15:
            lines.append(f"- ... 共 {len(overlap_islands)} 项")
    lines.append("")

    lines.append("### 特定准冲突分析")
    lines.append("")
    for target, in_broken in sorted(specific_overlap.items()):
        status = "✅ 断链源（链接不存在）" if in_broken else "❌ 非断链源（链接存在，疑为命名违规或内容重复）"
        lines.append(f"- **{target}**: {status}")
    lines.append("")

    lines.append("## 结论")
    lines.append("")
    if config_hits and len(broken_links) > 0:
        lines.append(f"✅ 确认旧路径迁移残留: {len(config_hits)} 处 + {len(broken_links)} 断链")
        lines.append(f"  建议修补以消除 {len(overlap)} 个孤岛（占孤岛总数 {pct:.1f}%）")
    elif config_hits:
        lines.append("⚠️ 存在旧路径配置引用，但无链接断链")
    elif broken_links:
        lines.append(f"⚠️ 无旧路径配置引用，但存在 {len(broken_links)} 个链接断链")
    else:
        lines.append("✅ 未发现任何路径迁移问题")
    lines.append("")

    lines.append("## 修复建议（待人工确认）")
    lines.append("- [ ] 配置替换：Step 1 发现 {len(config_hits)} 处旧路径需替换")
    lines.append("- [ ] 链接修复：Step 2 发现 {len(broken_links)} 条断链需修正指向")
    lines.append("- [ ] 孤岛净化：修补链接可消除约 {pct:.0f}% 的孤岛节点")

    lines.append("")
    lines.append("---")
    lines.append("*Phase 4.0 path_audit · 仅扫描报告，未执行修改*")

    report_path = STAGING / "path_audit_report_20260726.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n✅ 报告已生成: {report_path}")


if __name__ == "__main__":
    main()
