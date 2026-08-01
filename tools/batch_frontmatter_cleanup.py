#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADR-038 Step 8-9: 全库 Frontmatter 清洗（trust_level + quality 初始化）
用法：
  python batch_frontmatter_cleanup.py --dry-run    # 仅扫描，不修改
  python batch_frontmatter_cleanup.py --apply       # 实际修改
"""

import os, sys, re, yaml, argparse
from datetime import datetime
from collections import Counter

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
SCAN_ROOTS = [
    os.path.join(VAULT, "_approved"),
    os.path.join(VAULT, "_staging"),
    os.path.join(VAULT, "_archive"),
    os.path.join(VAULT, "_governance"),
    os.path.join(VAULT, "01_winclaw_core"),
    os.path.join(VAULT, "03_共享中枢"),
    os.path.join(VAULT, "其他工作文件"),
]

# ─── 物理位置 → trust_level 映射 ───
def get_trust_level_by_path(filepath):
    """按文件物理位置判定 trust_level"""
    rel = os.path.relpath(filepath, VAULT).lower().replace('\\', '/')
    if rel.startswith('_approved/') or rel.startswith('_governance/'):
        return 'L2'
    elif rel.startswith('_staging/'):
        return 'L1'
    elif rel.startswith('_archive/'):
        return 'L0'
    elif rel.startswith('01_winclaw_core/'):
        return 'L2'
    elif rel.startswith('03_共享中枢/'):
        return 'L1'
    elif rel.startswith('其他工作文件/'):
        return 'L1'
    return None  # 不确定的不改

# ─── quality 判定 ───
AI_CONTENT_MARKERS = [
    r'generated_by\s*:\s*AI',
    r'generated_by\s*:\s*主智能体',
    r'generated_by\s*:\s*合同助手',
    r'generated_by\s*:\s*采购助手',
    r'generated_by\s*:\s*投标助手',
    r'generated_by\s*:\s*经营分析助手',
    r'generated_by\s*:\s*系统分析师',
    r'generated_by\s*:\s*WinClaw',
]

SYSTEM_GENERATED_MARKERS = [
    r'auto_generated\s*:\s*true',
]

def guess_quality(frontmatter, filepath):
    """推断 quality 字段值"""
    fm_str = str(frontmatter)

    # 明确的人工审核标记
    if 'quality: verified' in fm_str or 'reviewer:' in fm_str or '审核人' in fm_str:
        return 'verified'

    # 系统自动生成
    for m in SYSTEM_GENERATED_MARKERS:
        if re.search(m, fm_str):
            return 'processed'

    # 日志/索引文件
    basename = os.path.basename(filepath).lower()
    if 'log' in basename or 'index' in basename or 'audit' in basename:
        return 'processed'

    # AI 生成
    for m in AI_CONTENT_MARKERS:
        if re.search(m, fm_str):
            return 'raw'

    return None  # 不确定的不加

# ─── Frontmatter 解析 ───
def parse_frontmatter(content):
    """解析 YAML frontmatter，返回 (frontmatter_dict, start_pos, end_pos)"""
    if not content.startswith('---'):
        return None, 0, 0
    second = content.find('---', 3)
    if second == -1:
        return None, 0, 0
    fm_text = content[3:second].strip()
    try:
        fm = yaml.safe_load(fm_text)
        if isinstance(fm, dict):
            return fm, 3, second + 3
    except Exception:
        pass
    return None, 0, 0

def scan_file(filepath):
    """扫描单个文件，返回建议的修改"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except Exception:
        return None

    fm, start, end = parse_frontmatter(content)
    if fm is None:
        return None

    changes = {}

    # Check trust_level
    target_tl = get_trust_level_by_path(filepath)
    if target_tl:
        current_tl = fm.get('trust_level', '')
        if str(current_tl) != target_tl:
            changes['trust_level'] = (current_tl, target_tl)

    # Check quality (only add if missing)
    if 'quality' not in fm:
        q = guess_quality(fm, filepath)
        if q:
            changes['quality'] = ('(缺失)', q)

    if not changes:
        return None

    return {
        'path': filepath,
        'changes': changes,
        'fm': fm,
    }

def main():
    parser = argparse.ArgumentParser(description="ADR-038 Frontmatter 清洗")
    parser.add_argument("--dry-run", action="store_true", help="仅扫描")
    parser.add_argument("--apply", action="store_true", help="实际修改")
    args = parser.parse_args()

    if not args.apply:
        args.dry_run = True

    # 收集所有 .md 文件
    all_files = []
    for root in SCAN_ROOTS:
        if not os.path.exists(root):
            continue
        for dirpath, _, filenames in os.walk(root):
            for fn in filenames:
                if fn.endswith('.md'):
                    all_files.append(os.path.join(dirpath, fn))

    print(f"扫描文件数: {len(all_files)}")

    results = []
    for fp in all_files:
        r = scan_file(fp)
        if r:
            results.append(r)

    # 统计
    tl_changes = Counter()
    q_changes = Counter()
    for r in results:
        for k, (old, new) in r['changes'].items():
            if k == 'trust_level':
                tl_changes[f"{old}→{new}"] += 1
            elif k == 'quality':
                q_changes[f"{new}"] += 1

    print(f"\n需要修改的文件: {len(results)}")
    print(f"\n--- trust_level 变更 ---")
    for k, v in tl_changes.most_common():
        print(f"  {k}: {v} 个文件")
    print(f"\n--- quality 新增 ---")
    for k, v in q_changes.most_common():
        print(f"  quality={k}: {v} 个文件")

    if args.dry_run:
        print(f"\n[Dry-Run] 以下为变更预览（前 20 条）:")
        for r in results[:20]:
            print(f"  {os.path.relpath(r['path'], VAULT)}:")
            for k, (old, new) in r['changes'].items():
                print(f"    {k}: {old} -> {new}")
        if len(results) > 20:
            print(f"  ... 还有 {len(results) - 20} 个文件")
        print(f"\n加 --apply 执行实际修改。")
        return

    # ─── 实际修改 ───
    applied = 0
    skipped = 0
    for r in results:
        try:
            with open(r['path'], 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
        except Exception:
            skipped += 1
            continue

        fm, start, end = parse_frontmatter(content)
        if fm is None:
            skipped += 1
            continue

        fm_text = content[start:end]
        lines = fm_text.split('\n')

        # 修改 trust_level
        if 'trust_level' in r['changes']:
            _, new_val = r['changes']['trust_level']
            for i, line in enumerate(lines):
                if re.match(r'\s*trust_level\s*:', line):
                    lines[i] = f"trust_level: {new_val}"
                    break
            else:
                lines.append(f"trust_level: {new_val}")

        # 添加 quality
        if 'quality' in r['changes']:
            _, new_val = r['changes']['quality']
            lines.append(f"quality: {new_val}")

        new_fm = '\n'.join(lines)
        new_content = '---\n' + new_fm + content[end:]

        try:
            with open(r['path'], 'w', encoding='utf-8') as f:
                f.write(new_content)
            applied += 1
        except Exception:
            skipped += 1

    print(f"\n实际修改: {applied} 个文件, 跳过: {skipped} 个文件")

if __name__ == "__main__":
    main()
