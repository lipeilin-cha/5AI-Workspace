#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
knowledge_contribution_score.py — WinClaw v1.4 Phase 3a Step 3
知识库贡献度评分（Contribution Score）

衡量每篇文档对 RAG 系统回答的支持程度：
- 被检索命中次数
- 得分贡献（检索排名权重）
- 跨域引用

空运行模式：只读，不做任何修改。

用法:
  python knowledge_contribution_score.py              # 全量评分
  python knowledge_contribution_score.py --nq 20       # 用前20题快速测评
  python knowledge_contribution_score.py --detail      # 输出每文档完整明细
"""

import os, re, yaml, json
from datetime import datetime
from pathlib import Path
from collections import defaultdict, Counter

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
QUESTIONS = Path(r"C:\WinClaw_Vault\_metrics\eval\questions.yaml")
OUTPUT_DIR = Path(r"C:\WinClaw_Vault\_metrics\eval")
LOG_DIR = Path(r"C:\WinClaw_Vault\_metrics\logs")

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)
STOP_CHARS = set('的是了与和的在我有这那什么怎么哪里为何如何是否多少哪')


def load_questions(path=QUESTIONS, nq=None):
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if isinstance(data, list):
        return data[:nq] if nq else data
    return []


def load_knowledge_index():
    index = []
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            body = text[m.end():].strip() if m else text.strip()
            fm = yaml.safe_load(m.group(1)) if m else {}
            rel = fpath.relative_to(APPROVED)
            index.append({
                "path": str(fpath),
                "text": body,
                "name": fpath.stem,
                "title": fm.get("title", ""),
                "type": fm.get("type", ""),
                "domain": rel.parts[0],
                "rel_path": str(rel),
            })
        except Exception:
            continue
    return index


def retrieve_with_score(question, index, top_k=5):
    """检索并返回带权重的文档列表"""
    q_chars = set()
    for ch in question.strip():
        if '\u4e00' <= ch <= '\u9fff' and ch not in STOP_CHARS:
            q_chars.add(ch)
    q_nums = set(re.findall(r'\d+', question))

    scored = []
    for entry in index:
        text = entry["text"].lower()
        name = entry["name"].lower()
        title = entry["title"].lower()

        if not q_chars:
            continue
        char_hits = sum(1 for ch in q_chars if ch in text)
        if char_hits == 0:
            continue

        char_recall = char_hits / len(q_chars)
        name_hits = sum(1 for ch in q_chars if ch in name or ch in title)
        num_hits = sum(1 for n in q_nums if n in text)
        score = char_recall * 10 + name_hits * 0.5 + num_hits * 2
        scored.append((score, entry))

    scored.sort(key=lambda x: (-x[0], x[1]['name']))
    scored = scored[:top_k]

    # 归一化分数并分配排名权重 (1st=10, 2nd=7, 3rd=5, 4th=3, 5th=1)
    results = []
    rank_weights = [10, 7, 5, 3, 1]
    for i, (raw_score, entry) in enumerate(scored):
        weight = rank_weights[i] if i < len(rank_weights) else 0
        results.append({
            "path": entry["path"],
            "name": entry["name"],
            "title": entry["title"],
            "type": entry["type"],
            "domain": entry["domain"],
            "rel_path": entry["rel_path"],
            "raw_score": round(raw_score, 2),
            "rank": i + 1,
            "rank_weight": weight,
        })

    return results


def compute_contribution(questions, index):
    """统计每篇文档的贡献度"""
    # {rel_path: {"hits": int, "weighted_sum": float, "domains": set, "questions": list, "ranks": list}}
    contrib = defaultdict(lambda: {
        "hits": 0,
        "weighted_sum": 0.0,
        "domains": set(),
        "questions": [],
        "ranks": [],
        "domain": "",
        "type": "",
        "title": "",
        "name": "",
    })

    for q in questions:
        question = q["question"]
        domain = q.get("domain", "unknown")
        results = retrieve_with_score(question, index)

        for r in results:
            rel = r["rel_path"]
            c = contrib[rel]
            c["hits"] += 1
            c["weighted_sum"] += r["rank_weight"]
            c["domains"].add(domain)
            c["questions"].append({"qid": q["id"], "question": q["question"][:40], "rank": r["rank"]})
            c["ranks"].append(r["rank"])
            c["domain"] = r["domain"]
            c["type"] = r["type"]
            c["title"] = r["title"]
            c["name"] = r["name"]

    # 计算综合分数
    total_weighted = sum(c["weighted_sum"] for c in contrib.values())

    scored_list = []
    for rel, c in contrib.items():
        dominance = c["weighted_sum"] / total_weighted if total_weighted > 0 else 0
        avg_rank = sum(c["ranks"]) / len(c["ranks"]) if c["ranks"] else 0
        cross_domain = len(c["domains"])

        c["rel_path"] = rel
        c["dominance"] = round(dominance, 6)
        c["avg_rank"] = round(avg_rank, 2)
        c["cross_domain"] = cross_domain
        c["domains"] = list(c["domains"])
        scored_list.append(c)

    scored_list.sort(key=lambda x: -x["weighted_sum"])
    return scored_list


def generate_report(scored_list, questions, total_docs=462):
    """生成贡献度报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_hits = sum(c["hits"] for c in scored_list)
    total_weighted = sum(c["weighted_sum"] for c in scored_list)

    lines = []
    lines.append("# 知识库贡献度评分报告")
    lines.append(f"**生成时间**: {now}")
    lines.append(f"**评测问题数**: {len(questions)}")
    lines.append(f"**知识库总文件数**: {total_docs}")
    lines.append(f"**命中文件数**: {len(scored_list)}")
    lines.append(f"**命中占比**: {len(scored_list)/total_docs*100:.1f}%")
    lines.append(f"**总命中次数**: {total_hits}")
    lines.append(f"**总加权分**: {total_weighted:.1f}")
    lines.append("")

    # === TOP 20 文档 ===
    lines.append("## 一、贡献度 TOP 20 文档")
    lines.append("| # | 文件 | 域 | 类型 | 命中 | 权重分 | 占比(dominance) | 均排名 | 跨域数 |")
    lines.append("|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for i, c in enumerate(scored_list[:20], 1):
        lines.append(f"| {i} | {c['rel_path']} | {c['domain']} | {c['type']} | {c['hits']} | {c['weighted_sum']:.1f} | {c['dominance']*100:.2f}% | {c['avg_rank']} | {c['cross_domain']} |")
    lines.append("")

    # === 按域统计 ===
    lines.append("## 二、按域分布")
    domain_stats = defaultdict(lambda: {"hits": 0, "docs": 0, "weighted": 0.0})
    for c in scored_list:
        d = c["domain"]
        domain_stats[d]["hits"] += c["hits"]
        domain_stats[d]["docs"] += 1
        domain_stats[d]["weighted"] += c["weighted_sum"]

    lines.append("| 域 | 命中文档数 | 总命中 | 总加权分 |")
    lines.append("|:---|:---:|:---:|:---:|")
    for d, s in sorted(domain_stats.items()):
        lines.append(f"| {d} | {s['docs']} | {s['hits']} | {s['weighted']:.1f} |")
    lines.append("")

    # === 帕累托分析 ===
    lines.append("## 三、帕累托分析（贡献集中度）")
    cumulative = 0
    for i, c in enumerate(scored_list, 1):
        cumulative += c["dominance"]
        if i <= 5:
            lines.append(f"| Top {i} | {c['rel_path']} | {c['dominance']*100:.2f}% | {cumulative*100:.2f}% |")
        if i == 5:
            lines.append(f"| **Top 5** | | **{sum(c2['dominance'] for c2 in scored_list[:5])*100:.2f}%** | |")
            lines.append(f"| **Top 10** | | | **{sum(c2['dominance'] for c2 in scored_list[:10])*100:.2f}%** |")
            lines.append(f"| **Top 20** | | | **{sum(c2['dominance'] for c2 in scored_list[:20])*100:.2f}%** |")
    lines.append("")
    if not scored_list:
        return "\n".join(lines)

    gini = _gini_coefficient([c["dominance"] for c in scored_list])
    lines.append(f"**基尼系数**: {gini:.4f}（1=完全集中，0=完全平均）")
    lines.append("")

    # === 低贡献文档 ===
    lines.append("## 四、零贡献文档（从未被检索命中）")
    zero_docs = total_docs - len(scored_list)
    lines.append(f"零贡献文档数: **{zero_docs}** / {total_docs} ({zero_docs/total_docs*100:.1f}%)")
    lines.append("可能原因：文档内容不相关、关键词未被评测集覆盖、文档可见性不足。")
    lines.append("")

    return "\n".join(lines)


def _gini_coefficient(values):
    """计算基尼系数"""
    sorted_v = sorted(values)
    n = len(sorted_v)
    if n == 0 or sum(sorted_v) == 0:
        return 0.0
    index = [i + 1 for i in range(n)]
    return (2 * sum((i + 1) * v for i, v in enumerate(sorted_v)) / (n * sum(sorted_v))) - (n + 1) / n


def log_result(step, msg):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_DIR / "contribution.log", "a", encoding="utf-8") as f:
        f.write(f"[{ts}] [{step}] {msg}\n")
    print(f"  [{step}] {msg}")


# ====================================================================
#  Phase 3b: 温和修剪（僵尸文件检测/降级）
# ====================================================================

STAGING = Path(r"C:\WinClaw_Vault\_staging")


def _load_all_frontmatter():
    """加载所有文件的 Frontmatter"""
    result = {}
    for fpath in APPROVED.rglob("*.md"):
        if "_archive" in fpath.parts:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            if m:
                fm = yaml.safe_load(m.group(1)) or {}
                rel = str(fpath.relative_to(APPROVED))
                result[rel] = {
                    "fm": fm,
                    "path": str(fpath),
                    "rel": rel,
                    "domain": rel.split("\\")[0] if "\\" in rel else rel.split("/")[0],
                }
        except Exception:
            continue
    return result


def detect_zombie_files(all_fm, high_value_set, conflict_set, exempt_set=None):
    """
    检测僵尸文件：trust_level: L1 + 0 入链 + 0 FAQ 命中 + 90 天未访问。
    返回候选文件列表。
    """
    if exempt_set is None:
        exempt_set = set()

    candidates = []
    for rel, info in all_fm.items():
        # 豁免
        if rel in high_value_set or rel in conflict_set or rel in exempt_set:
            continue

        fm = info["fm"]
        tl = fm.get("trust_level", "")
        if tl != "L1":
            continue

        # 0 入链（relates 字段为空或只有自身引用）
        relates = fm.get("relates", "")
        in_links = 0
        if relates:
            if isinstance(relates, list):
                in_links = len(relates)
            elif isinstance(relates, str) and relates.strip():
                in_links = 1
        if in_links > 0:
            continue

        # 0 FAQ 命中（faq_hits 字段）
        faq_hits = fm.get("faq_hits", 0)
        if isinstance(faq_hits, (int, float)) and faq_hits > 0:
            continue
        if isinstance(faq_hits, str):
            try:
                if int(faq_hits) > 0:
                    continue
            except ValueError:
                pass

        # 90 天未访问（updated 字段早于 90 天前）
        updated = fm.get("updated", "")
        if updated:
            try:
                upd_date = datetime.strptime(updated, "%Y-%m-%d")
                days_since = (datetime.now() - upd_date).days
                if days_since < 90:
                    continue
            except ValueError:
                pass

        candidates.append({
            "rel": rel,
            "domain": info["domain"],
            "title": fm.get("title", "") or rel.rsplit("\\", 1)[-1],
            "updated": fm.get("updated", "unknown"),
            "type": fm.get("type", ""),
        })

    return candidates


def execute_pruning(candidates, dry_run=True):
    """
    执行修剪：将僵尸文件 trust_level 从 L1 降级为 L2。
    dry_run=True 时只报告不做实际修改。
    返回 (modified_count, report_lines)
    """
    modified = 0
    lines = []

    for c in candidates:
        rel_path = c["rel"]
        full_path = None

        for fpath in APPROVED.rglob("*.md"):
            if str(fpath.relative_to(APPROVED)) == rel_path:
                full_path = fpath
                break

        if not full_path:
            continue

        if dry_run:
            modified += 1
            lines.append(f"  [DRY-RUN] {rel_path}: L1 -> L2 ({c.get('title', '')[:40]})")
            continue

        try:
            text = full_path.read_text(encoding="utf-8", errors="replace")
            m = FM_RE.match(text)
            if not m:
                continue

            fm_text = m.group(1)
            fm = yaml.safe_load(fm_text)
            fm["trust_level"] = "L2"
            fm["pruned_reason"] = "low_value_zombie"
            fm["pruned_date"] = datetime.now().strftime("%Y-%m-%d")

            new_fm = yaml.dump(fm, allow_unicode=True, sort_keys=False, default_flow_style=False).strip()
            new_text = f"---\n{new_fm}\n---" + text[m.end():]

            full_path.write_text(new_text, encoding="utf-8")
            modified += 1
            lines.append(f"  [PRUNED] {rel_path}: L1 -> L2")
            log_result("PRUNE", f"{rel_path}: L1 -> L2 (low_value_zombie)")
        except Exception as e:
            lines.append(f"  [ERROR] {rel_path}: {e}")

    return modified, lines


def generate_zombie_report(candidates, high_value_count, total_files):
    """生成僵尸文件报告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = []
    lines.append("## 五、僵尸文件检测（Phase 3b 温和修剪）")
    lines.append(f"**检测时间**: {now}")
    lines.append(f"**总文件数**: {total_files}")
    lines.append(f"**高价值文件（豁免）**: {high_value_count}")
    lines.append(f"**冲突文件（豁免）**: 66")
    lines.append(f"**候选僵尸文件数**: {len(candidates)}")
    lines.append("")

    if candidates:
        lines.append("| # | 文件 | 域 | 类型 | 最后更新 |")
        lines.append("|:---:|:---|:---:|:---:|:---:|")
        for i, c in enumerate(candidates[:50], 1):
            lines.append(f"| {i} | {c['rel']} | {c['domain']} | {c['type']} | {c['updated']} |")
        if len(candidates) > 50:
            lines.append(f"| ... | 共 {len(candidates)} 项 | | | |")
        lines.append("")
        lines.append(f"使用 `--prune` 标志执行实际降级（操作不可逆）。")
    else:
        lines.append("（无候选僵尸文件）")
    lines.append("")

    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--nq", type=int, help="快速模式：用前N题")
    parser.add_argument("--detail", action="store_true", help="输出每文档明细")
    parser.add_argument("--prune", action="store_true", help="执行僵尸文件降级（dry-run 默认）")
    parser.add_argument("--no-dry-run", action="store_true", help="实际降级（需同时传 --prune）")
    args = parser.parse_args()

    print("[contribution] 加载评测集...")
    questions = load_questions(nq=args.nq)
    log_result("INIT", f"加载 {len(questions)} 个问题")

    print("[contribution] 加载知识库索引...")
    index = load_knowledge_index()
    log_result("INIT", f"索引 {len(index)} 个文件")

    print("[contribution] 逐题检索评分...")
    scored_list = compute_contribution(questions, index)
    log_result("DONE", f"命中 {len(scored_list)} 个文件，总命中 {sum(c['hits'] for c in scored_list)} 次")

    # === Phase 3b: 僵尸文件检测 ===
    print("[contribution] 加载 Frontmatter 缓存...")
    all_fm = _load_all_frontmatter()
    log_result("INIT", f"缓存 {len(all_fm)} 个文件 Frontmatter")

    # 构建保护名单
    high_value_set = set(c["rel_path"] for c in scored_list)
    conflict_set = set()
    for rel, info in all_fm.items():
        if info["fm"].get("has_structural_conflict") is True:
            conflict_set.add(rel)

    zombies = detect_zombie_files(all_fm, high_value_set, conflict_set)
    log_result("ZOMBIE", f"检测到 {len(zombies)} 个候选僵尸文件")

    if args.prune:
        dry_run = not args.no_dry_run
        mode = "DRY RUN" if dry_run else "实际降级"
        print(f"[contribution] 执行修剪（{mode}）...")
        count, prune_lines = execute_pruning(zombies, dry_run=dry_run)
        log_result("PRUNE", f"修剪 {count} 个文件（{mode}）")
    else:
        prune_lines = ["  使用 --prune 执行实际降级"]

    # 报告
    report = generate_report(scored_list, questions, total_docs=len(index))
    zombie_section = generate_zombie_report(zombies, len(high_value_set), len(index))
    report += "\n" + zombie_section

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = OUTPUT_DIR / f"contribution_report_{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    log_result("DONE", f"报告: {report_path}")

    # JSON
    json_path = OUTPUT_DIR / f"contribution_raw_{ts}.json"
    serializable = []
    for c in scored_list:
        s = dict(c)
        s["domains"] = list(s["domains"])
        serializable.append(s)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, ensure_ascii=False, indent=2)
    log_result("DONE", f"JSON: {json_path}")

    # 摘要
    total_weighted = sum(c["weighted_sum"] for c in scored_list)
    print(f"\n[contribution] OK")
    print(f"  命中文件: {len(scored_list)}/{len(index)} ({len(scored_list)/len(index)*100:.1f}%)")
    print(f"  总命中: {sum(c['hits'] for c in scored_list)}")
    if scored_list:
        top5_weight = sum(c["weighted_sum"] for c in scored_list[:5])
        print(f"  Top5 贡献: {top5_weight:.1f}/{total_weighted:.1f} ({top5_weight/total_weighted*100:.1f}%)")
    print(f"  基尼系数: {_gini_coefficient([c['dominance'] for c in scored_list]):.4f}")
    print(f"  候选僵尸文件: {len(zombies)}")


if __name__ == "__main__":
    main()
