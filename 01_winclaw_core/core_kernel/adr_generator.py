#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
adr_generator.py — WinClaw v1.5 Phase 2 Task 3
ADR 草案生成器

读取 conflict_arbitrator.py 的仲裁结果，
为每个冲突生成单独的 ADR 草案文件。

输出格式：
  _staging/adr-2026-0xx-arbitration-<stem>.md
  包含：冲突类型、双方ID、权重得分对比、建议操作、关联证据
"""

import os, re, json
from datetime import datetime
from pathlib import Path

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
STAGING = Path(r"C:\WinClaw_Vault\_staging")
EVAL_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
COGNITIVE_MAP = EVAL_DIR

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)


def load_arbitration():
    path = EVAL_DIR / "arbitration_result.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_cosine_lookup():
    """加载认知映射的 Cosine 值用于引用"""
    files = sorted(EVAL_DIR.glob("cognitive_map_*.json"))
    if not files:
        return {}
    with open(files[-1], "r", encoding="utf-8") as f:
        data = json.load(f)
    lookup = {}
    for rel in data.get("top_relations", []):
        lookup[(rel["source"], rel["target"])] = rel
        lookup[(rel["target"], rel["source"])] = rel
    return lookup


def get_stem(rel_path):
    name = rel_path.replace("\\", "/").split("/")[-1]
    return name.replace(".md", "")


def get_file_text(rel_path):
    for fpath in APPROVED.rglob("*.md"):
        try:
            r = str(fpath.relative_to(APPROVED))
            if r == rel_path:
                return fpath.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
    return ""


def truncate_text(text, max_len=200):
    """截取文本前 max_len 字"""
    text = re.sub(r'^---[\s\S]*?---\n*', '', text)
    text = re.sub(r'[#\*\-]', '', text).strip()
    return text[:max_len] + "..." if len(text) > max_len else text


def generate_adr(rel, arb, index, cosine_lookup):
    """为单个冲突生成 ADR 草案"""
    now = datetime.now()
    stem = get_stem(rel)
    safe_stem = re.sub(r'[^\w]', '_', stem)[:40]
    adr_id = f"ADR-2026-{index:03d}"
    filename = f"{adr_id.lower()}-{safe_stem}.md"
    path = STAGING / filename

    category = arb["category"]
    mode = arb["mode"]
    scores = arb["scores"]
    recommendation = arb["recommendation"]

    # 获取文件信息
    file_text = get_file_text(rel)
    file_summary = truncate_text(file_text) if file_text else ""

    lines = []
    lines.append(f"# {adr_id}: {stem}")
    lines.append("")
    lines.append(f"- **生成时间**: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"- **冲突文件**: `{rel}`")
    lines.append(f"- **冲突类别**: {category}")
    lines.append(f"- **仲裁模式**: {mode}")
    lines.append("")
    lines.append("## 冲突双方")
    lines.append("")
    lines.append("| # | 文件 | 权重得分 |")
    lines.append("|:---:|:---|---:|")
    for i, s in enumerate(scores, 1):
        sf = s["file"].replace("\\", "/").split("/")[-1][:45]
        lines.append(f"| {i} | {sf} | {s['score']:.4f} |")
    lines.append("")

    lines.append("## 仲裁建议")
    lines.append("")
    lines.append(f"{recommendation}")
    lines.append("")

    # 关联证据
    lines.append("## 关联证据")
    lines.append("")
    for s in scores:
        peer = s["file"]
        if peer == rel:
            continue
        pair = cosine_lookup.get((rel, peer))
        if pair:
            lines.append(f"- **Cosine 相似度** ({get_stem(rel)} ↔ {get_stem(peer)}): {pair.get('cosine', 'N/A'):.4f}")
            lines.append(f"- **F1 分数**: {pair.get('f1', 'N/A'):.4f}")
            lines.append(f"- **Precision**: {pair.get('precision', 'N/A'):.4f}")
            lines.append(f"- **Recall**: {pair.get('recall', 'N/A'):.4f}")
    lines.append("")

    # 决策表单
    lines.append("## 人工终审")
    lines.append("")
    lines.append("- [ ] 采纳仲裁建议")
    lines.append("- [ ] 否决，原因：")
    lines.append("- [ ] 需要进一步审查")
    lines.append("")

    # 原始文件摘要
    if file_summary:
        lines.append("## 原始文件摘要")
        lines.append("")
        lines.append(f"```")
        lines.append(file_summary)
        lines.append("```")
        lines.append("")

    lines.append("---")
    lines.append(f"*自动生成 | WinClaw v1.5 Phase 2 adr_generator | 等待人工终审*")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return filename


def main():
    print("[adr] 加载仲裁结果...")
    data = load_arbitration()
    results = data.get("results", {})

    print("[adr] 加载认知映射数据...")
    cosine_lookup = load_cosine_lookup()
    print(f"[adr] {len(cosine_lookup)} 条 Cosine 记录")

    print(f"[adr] 生成 {len(results)} 个 ADR 草案...")
    generated = []
    for i, (rel, arb) in enumerate(sorted(results.items(),
                                           key=lambda x: -x[1]["scores"][0]["score"])):
        filename = generate_adr(rel, arb, i + 1, cosine_lookup)
        generated.append(filename)
        if i < 5:
            print(f"  #{i+1}: {filename} [{arb['category']}]")

    print(f"\n[adr] OK  共生成 {len(generated)} 个 ADR 草案")
    print(f"[adr] 位置: _staging/adr-2026-*.md")


if __name__ == "__main__":
    main()
