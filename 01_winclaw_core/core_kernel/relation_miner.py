#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
relation_miner.py — WinClaw v1.4 关联挖掘机
每周自动扫描 _staging/ 和 _approved/ 的新增文件，提取实体关键词，
与现有知识库做语义相似度匹配，输出关联建议。

执行流程:
  1. 扫描近期变更文件（默认 7 天内）
  2. 从文件名和 frontmatter 提取实体关键词
  3. 与 _approved/ 全库 Title/ID 做 Jaccard/TF 相似度匹配
  4. 优先处理带 has_structural_conflict: true 的文件
  5. 输出关联建议至 _staging/relation_suggestions_*.md

用法:
  python relation_miner.py                      # 全量扫描
  python relation_miner.py --days 14            # 扫描 14 天内变更
  python relation_miner.py --file <path>        # 单文件增量分析
"""

import os, re, yaml, json
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher

# === 配置 ===
APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
OUTPUT = Path(r"C:\WinClaw_Vault\_staging")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)

# 停用词
STOP_WORDS = {"的", "了", "与", "和", "及", "或", "在", "是", "有", "为",
              "以", "之", "不", "从", "到", "于", "这", "那", "其", "中",
              "一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
              "上", "下", "左", "右", "内", "外", "前", "后", "制式版", "示例版",
              "合同", "模板", "附件", "标准", "管理", "规定", "办法", "制度",
              "协议", "证书", "说明", "清单", "台账"}

# 第 2 层停用（针对合同模板泛化匹配的过滤）
STRONG_STOP = {"制式版", "示例版", "合同", "模板", "附件", "使用说明",
               "合同使用说明", "物资采购合同", "设备采购合同"}


def parse_fm(fpath):
    try:
        text = fpath.read_text(encoding="utf-8")
        m = FM_RE.match(text)
        if not m:
            return None, ""
        return yaml.safe_load(m.group(1)) or {}, text
    except Exception:
        return None, ""


def extract_keywords(fpath, fm):
    """从文件名和 frontmatter 提取关键实体词"""
    stem = fpath.stem
    # 去停用词、分词（按常见分隔符拆分）
    tokens = set()
    for chunk in re.split(r'[_\-\s（(）)/]+', stem):
        chunk = chunk.strip()
        if chunk and chunk not in STOP_WORDS and len(chunk) > 1:
            tokens.add(chunk)

    # frontmatter 中的 title
    if fm and fm.get("title"):
        for chunk in re.split(r'[_\-\s（(）)/]+', fm["title"]):
            chunk = chunk.strip()
            if chunk and chunk not in STOP_WORDS and len(chunk) > 1:
                tokens.add(chunk)

    # tags
    if fm and fm.get("tags"):
        for tag in (fm["tags"] if isinstance(fm["tags"], list) else [fm["tags"]]):
            tokens.add(str(tag))

    return tokens


def get_domain(fpath):
    """获取文件的业务域（第一级子目录名）"""
    parts = fpath.relative_to(APPROVED).parts
    return parts[0] if parts else "unknown"


def compute_similarity(tokens_a, tokens_b):
    """Jaccard 相似度 + 最长公共子序列加权"""
    if not tokens_a or not tokens_b:
        return 0.0
    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b
    jaccard = len(intersection) / len(union) if union else 0.0

    # 名称后缀匹配 boosting: 检查文件名整体相似度
    return jaccard


def scan_approved_index():
    """建立 _approved/ 全库的【路径, 实体词集, frontmatter, has_conflict】索引"""
    index = []
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        fm, _ = parse_fm(fpath)
        tokens = extract_keywords(fpath, fm)
        has_conflict = False
        if fm:
            has_conflict = fm.get("has_structural_conflict", False)
        index.append({
            "path": fpath,
            "tokens": tokens,
            "fm": fm or {},
            "domain": get_domain(fpath),
            "has_conflict": has_conflict,
            "size": fpath.stat().st_size,
        })
    return index


def scan_recent_files(days=7):
    """扫描近期新增/变更的文件（staging + approved）"""
    cutoff = datetime.now().timestamp() - days * 86400
    recent = []
    for root in [STAGING, APPROVED]:
        if not root.exists():
            continue
        for fpath in root.rglob("*.md"):
            if "_archive" in fpath.parts:
                continue
            mtime = fpath.stat().st_mtime
            if mtime > cutoff:
                fm, _ = parse_fm(fpath)
                recent.append({
                    "path": fpath,
                    "tokens": extract_keywords(fpath, fm),
                    "fm": fm or {},
                    "domain": get_domain(fpath) if str(fpath).startswith(str(APPROVED)) else "staging",
                    "has_conflict": fm.get("has_structural_conflict", False) if fm else False,
                })
    return recent


def find_suggestions(target, index, top_n=5):
    """为目标文件找关联建议"""
    target_tokens = target["tokens"]
    if not target_tokens:
        return []

    scored = []
    for entry in index:
        if entry["path"] == target["path"]:
            continue
        sim = compute_similarity(target_tokens, entry["tokens"])
        if sim > 0:
            # 提升：冲突文件优先、同域优先
            boost = 0.0
            if entry["has_conflict"]:
                boost += 0.15
            if entry["domain"] == target["domain"]:
                boost += 0.05
            scored.append((sim + boost, entry))

    scored.sort(key=lambda x: (-x[0], x[1]['domain']))
    return scored[:top_n]


def generate_report(suggestions_by_file, recent_count, index_total):
    """生成关联建议报告"""
    lines = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines.append(f"# 关联挖掘建议报告")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**扫描范围**: {recent_count} 个近期文件, {index_total} 个已索引知识")
    lines.append("")
    lines.append(f"| 源文件 | 建议关联 | 相似度 | 域 | 冲突标注 |")
    lines.append(f"|:---|:---|:---:|:---:|:---:|")

    total_suggestions = 0
    for fpath_str, suggestions in sorted(suggestions_by_file.items()):
        src_path = Path(fpath_str)
        for sim, entry in suggestions[:3]:  # 每文件最多3条
            total_suggestions += 1
            conflict_mark = "⚠️" if entry["has_conflict"] else ""
            lines.append(
                f"| {src_path.name} | {entry['path'].name} | {sim:.2f} | "
                f"{entry['domain']} | {conflict_mark} |"
            )

    lines.append("")
    lines.append(f"**共 {total_suggestions} 条关联建议**")
    lines.append("")
    lines.append("### 优先处理（冲突文件相关）")
    priority = [
        (p, s) for p, s in sorted(suggestions_by_file.items())
        if any(e["has_conflict"] for _, e in s)
    ]
    if priority:
        for p, s in priority:
            lines.append(f"- **{Path(p).name}** → {', '.join(e['path'].name for _, e in s[:3])}")
    else:
        lines.append("（无冲突文件匹配项）")

    lines.append("")
    lines.append("---")
    lines.append("_WinClaw v1.4 relation_miner · 自动生成_")
    lines.append("")

    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.4 关联挖掘机")
    parser.add_argument("--days", type=int, default=7, help="扫描天数范围")
    parser.add_argument("--file", help="单文件路径（增量分析）")
    args = parser.parse_args()

    print(f"[relation_miner] 建立 _approved/ 索引...")
    index = scan_approved_index()
    print(f"[relation_miner] 已索引 {len(index)} 个文件")

    if args.file:
        fpath = Path(args.file)
        fm, _ = parse_fm(fpath)
        targets = [{
            "path": fpath,
            "tokens": extract_keywords(fpath, fm),
            "fm": fm or {},
            "domain": get_domain(fpath) if str(fpath).startswith(str(APPROVED)) else "staging",
            "has_conflict": fm.get("has_structural_conflict", False) if fm else False,
        }]
        print(f"[relation_miner] 单文件分析: {fpath.name}")
    else:
        targets = scan_recent_files(args.days)
        print(f"[relation_miner] 发现 {len(targets)} 个近期文件")

    suggestions_by_file = {}
    for t in targets:
        s = find_suggestions(t, index)
        if s:
            suggestions_by_file[str(t["path"])] = s

    report = generate_report(suggestions_by_file, len(targets), len(index))

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    outpath = OUTPUT / f"relation_suggestions_{ts}.md"
    outpath.write_text(report, encoding="utf-8")
    print(f"[relation_miner] 报告已保存: {outpath}")
    print(f"[relation_miner] {len(suggestions_by_file)} 个文件有关联建议")


if __name__ == "__main__":
    main()
