#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
trigger_evolution.py - WinClaw 知识收割引擎 v2.0 (2026-08-01)

功能：
1. scan_approved     - 扫描 _approved 待收割文件（不直接移动 _staging！审批门禁 §1.6-4/6）
2. analyze_errors    - 根因分析：读取 logs/error.log 提取失败案例 + 简单根因分类（§1.6-2/3）
3. dedupe_similar    - 语义相似度 >90% 自动合并（奥卡姆剃刀 §1.6-5）
4. trigger_index     - 触发索引重建

安全约束（§1.6-4/6 审批门禁）：
- 禁止直接移动 _staging/dev_wip 文件到 _approved（无审批不入生产）
- 只读取 error.log / evolution.log 做根因分析，不修改业务库

用法：
    python trigger_evolution.py                 # 完整收割（分析+去重+索引）
    python trigger_evolution.py --analyze       # 仅根因分析
    python trigger_evolution.py --dedupe        # 仅相似度去重（干跑）
    python trigger_evolution.py --dedupe --apply  # 相似度去重（实际合并）
"""
import os, sys, json, re, hashlib, shutil
from datetime import datetime
from collections import Counter

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED = os.path.join(VAULT, "_approved")
STAGING = os.path.join(VAULT, "_staging")
LOG_DIR = os.path.join(VAULT, "logs")
EVOLUTION_LOG = os.path.join(LOG_DIR, "evolution.log")
ERROR_LOG = os.path.join(LOG_DIR, "error.log")

def log(msg):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(EVOLUTION_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def scan_approved():
    """扫描 _approved 下 md 文件（只读，不移动）。
    ADR-038: 仅处理 quality:raw + trust_level:L1 的文件。"""
    if not os.path.exists(APPROVED):
        return []
    files = []
    for root, _, fs in os.walk(APPROVED):
        for f in fs:
            if f.endswith(".md"):
                fp = os.path.join(root, f)
                # ADR-038: 过滤条件
                try:
                    content = open(fp, encoding="utf-8", errors="replace").read(2000)
                    # 检查 quality: raw 和 trust_level: L1
                    has_raw = re.search(r'quality\s*:\s*raw', content)
                    has_l1 = re.search(r'trust_level\s*:\s*L1', content)
                    if has_raw and has_l1:
                        files.append(fp)
                except Exception:
                    pass
    return files

# ============ 根因分析（§1.6-2/3）============
ERROR_PATTERNS = [
    ("超时", ["timeout", "timed out", "超时"]),
    ("网络/连接", ["connection", "network", "socket", "ECONN", "连接"]),
    ("权限", ["permission", "denied", "access", "权限", "拒绝"]),
    ("配置", ["config", "schema", "invalid", "非法", "配置"]),
    ("资源", ["memory", "out of", "disk", "内存", "磁盘"]),
    ("语法/解析", ["parse", "syntax", "traceback", "SyntaxError", "语法"]),
]

def analyze_errors(limit=200):
    """根因分析：读取 error.log / evolution.log 提取失败案例并分类"""
    cases = []
    sources = [ERROR_LOG, EVOLUTION_LOG]
    for src in sources:
        if not os.path.exists(src):
            continue
        try:
            with open(src, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()[-limit:]
        except Exception:
            continue
        for ln in lines:
            if not ln.strip():
                continue
            low = ln.lower()
            # 只收集错误/失败类
            if not any(k in low for k in ["error", "fail", "exception", "错误", "失败"]):
                continue
            # 分类
            cat = "其他"
            for cname, kws in ERROR_PATTERNS:
                if any(k.lower() in low for k in kws):
                    cat = cname
                    break
            cases.append((cat, ln.strip()[:200]))
    return cases

# ============ 相似度合并（§1.6-5 奥卡姆剃刀）============
def _token_set(text):
    return set(re.findall(r'[\w\u4e00-\u9fff]+', text.lower()))

def similarity(a, b):
    """Jaccard 相似度（0~1）"""
    sa, sb = _token_set(a), _token_set(b)
    if not sa or not sb:
        return 0.0
    inter = len(sa & sb)
    union = len(sa | sb)
    return inter / union if union else 0.0

def dedupe_similar(files, threshold=0.90, apply=False):
    """语义相似度 >90% 自动合并候选（奥卡姆剃刀 §1.6-5）"""
    merged = []
    keep = []
    for i, f in enumerate(files):
        try:
            text = open(f, encoding="utf-8", errors="replace").read(2000)
        except Exception:
            continue
        dup = None
        for j in range(i):
            if j in keep or j >= len(files):
                continue
            try:
                text_j = open(files[j], encoding="utf-8", errors="replace").read(2000)
            except Exception:
                continue
            if similarity(text, text_j) >= threshold:
                dup = files[j]
                break
        if dup:
            merged.append((f, dup, round(similarity(text, open(dup, encoding="utf-8", errors="replace").read(2000)), 4)))
            if apply:
                # 合并：较新文件移入 _archive（不删除！）
                arc = os.path.join(VAULT, "_archive", "evolution_merge", os.path.basename(f))
                os.makedirs(os.path.dirname(arc), exist_ok=True)
                shutil.move(f, arc)
                log(f"MERGED {f} -> {arc} (sim={merged[-1][2]})")
        else:
            keep.append(i)
    return merged

def trigger_index():
    """调用 rebuild_cross_index.py（如果存在）"""
    rebuilder = os.path.join(VAULT, "tools", "rebuild_cross_index.py")
    if os.path.exists(rebuilder):
        log("Triggering index rebuild...")
        os.system(f'python "{rebuilder}" --full-rebuild')

def main():
    import argparse
    parser = argparse.ArgumentParser(description="知识收割引擎（根因分析 + 相似度合并 + 审批门禁）")
    parser.add_argument("--analyze", action="store_true", help="仅根因分析")
    parser.add_argument("--dedupe", action="store_true", help="相似度去重（干跑，不实际合并）")
    parser.add_argument("--apply", action="store_true", help="实际执行合并（需 --dedupe）")
    args = parser.parse_args()

    log("Evolution harvest started.")

    if args.analyze or not (args.dedupe):
        # 根因分析
        cases = analyze_errors()
        if cases:
            c = Counter(x[0] for x in cases)
            print(f"ERROR_CASES={len(cases)}")
            for cat, n in c.most_common():
                print(f"  {cat}: {n}")
            print("ROOT_CAUSE_SAMPLE:")
            seen = set()
            for cat, text in cases:
                if cat not in seen:
                    seen.add(cat)
                    print(f"  [{cat}] {text[:120]}")
        else:
            print("ERROR_CASES=0 (无错误日志)")
        if args.analyze:
            log("Analysis finished.")
            return

    # 相似度合并
    files = scan_approved()
    if args.dedupe:
        merged = dedupe_similar(files, threshold=0.90, apply=args.apply)
        if merged:
            print(f"DUPLICATE_CANDIDATES={len(merged)}")
            for a, b, s in merged[:10]:
                print(f"  {s:.2f} {os.path.basename(a)} ~ {os.path.basename(b)}")
        else:
            print("DUPLICATE_CANDIDATES=0")
        log(f"Dedupe scan: {len(merged)} candidates (apply={args.apply})")

    # 索引触发
    trigger_index()
    log("Evolution harvest finished.")

if __name__ == "__main__":
    main()
