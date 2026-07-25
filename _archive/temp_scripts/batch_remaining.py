#!/usr/bin/env python3
"""batch_remaining.py: Process remaining contract_mgmt files (法规库, 经验库, 模板库, 制度法规, root)."""

import os, re, json, datetime
from pathlib import Path

STAGING = Path(r"C:\WinClaw_Vault\_staging\contract_mgmt")
APPROVED = Path(r"C:\WinClaw_Vault\_approved\contract_mgmt")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\batch_remaining_log.json")

# Already processed directories to skip
SKIP_DIRS_RE = [r'01_基础库', r'03_合同模板']

def should_skip(path):
    for pat in SKIP_DIRS_RE:
        if re.search(pat, str(path)):
            return True
    return False

def extract_fm(content):
    if not content.startswith('---'):
        return {}, content
    rest = content[3:]
    idx = rest.find('\n---')
    if idx == -1:
        return {}, content
    body = rest[idx+4:]
    fm = {}
    for line in rest[:idx].strip().split('\n'):
        if ':' in line:
            k, _, v = line.partition(':')
            fm[k.strip()] = v.strip()
    return fm, body

def write_text(path, text):
    with open(str(path), 'w', encoding='utf-8') as f:
        f.write(text)

def domain_for(path_str, stem):
    """Determine the knowledge domain based on path."""
    if '法规库' in path_str or '制度法规' in path_str:
        return 'regulation'
    elif '经验库' in path_str:
        return 'experience'
    elif '模板' in path_str and '合同模板' not in path_str:
        return 'template'
    elif '规则库' in path_str and '法规库' not in path_str and '审核标准' not in path_str:
        return 'rule'
    else:
        return 'note'

def file_type_for(stem, path_str):
    """Determine file type for Frontmatter."""
    if '法规' in stem or '制度' in path_str or '办法' in stem:
        return 'rule'
    elif '风险' in stem or '评估' in stem:
        return 'rule'
    elif '审核' in stem or '审查' in stem:
        return 'rule'
    elif '指南' in stem or '手册' in stem:
        return 'rule'
    elif '模板' in stem or '卡' in stem or '收集' in stem or 'README' in stem:
        return 'template'
    elif 'FAQ' in stem or '案例' in stem:
        return 'note'
    elif '培训' in stem:
        return 'note'
    else:
        return 'note'

def tags_for(stem, path_str, ftype):
    tags = ['合同管理']
    if '法规' in path_str or '法规' in stem:
        tags.extend(['法规库', '法律法规'])
    if '经验' in path_str:
        tags.extend(['经验库', '最佳实践'])
    if '制度' in path_str or '办法' in stem:
        tags.append('制度法规')
    if '培训' in stem:
        tags.append('培训资料')
    if '风险' in stem:
        tags.append('风险评估')
    if '审核' in stem:
        tags.append('审核标准')
    return json.dumps(tags, ensure_ascii=False)

results = []
processed_dirs = set()

# Walk all .md files in staging/contract_mgmt (excluding 01_基础库 and 03_合同模板)
for fpath in sorted(STAGING.rglob('*.md')):
    rel = str(fpath.relative_to(STAGING))
    
    # Skip already processed
    if should_skip(rel):
        continue
    # Skip files in 审核标准/ (already processed)
    if '审核标准' in str(fpath):
        continue
    
    content = open(str(fpath), encoding='utf-8').read()
    old_fm, body = extract_fm(content)
    stem = fpath.stem
    dt = old_fm.get('effective_date', '2026-07-24').replace('-', '')
    if not dt or len(dt) < 8:
        dt = '20260724'
    # Format: YYYY-MM-DD
    date_str = f"{dt[:4]}-{dt[4:6]}-{dt[6:8]}"
    
    ftype = file_type_for(stem, str(fpath))
    domain = domain_for(str(fpath), stem)
    
    # Build dest filename: {prefix}-{stem_clean}-{date}.md
    clean_stem = re.sub(r'[（(][^）)]*[）)]', '', stem)
    clean_stem = re.sub(r'[①-⑯]', lambda m: f'{["","01","02","03","04","05","06","07","08","09","10","11","12","13","14","15","16"][ord(m.group(0))-ord("①")]}-', clean_stem)
    clean_stem = clean_stem.strip().rstrip('-')
    
    dest = APPROVED / f'{ftype}-{clean_stem}-{date_str}.md'
    
    new_fm = (
        "---\n"
        f"id: contract-{clean_stem}\n"
        f"title: {stem}\n"
        f"type: {ftype}\n"
        "status: approved\n"
        "owner: contract\n"
        f"created: {date_str}\n"
        f"updated: {date_str}\n"
        f"tags: {tags_for(stem, str(fpath), ftype)}\n"
        "related: []\n"
        "reviewed_by: system-analyst\n"
        "reviewed_date: 2026-07-24\n"
        "---"
    )
    full = new_fm + '\n' + body
    
    # Detect duplicate dest (same name already written)
    existing = [r for r in results if r['dest'] == str(dest)]
    if existing:
        # For duplicates, add a suffix from parent directory
        parent_dir = fpath.parent.name
        dest2 = APPROVED / f'{ftype}-{clean_stem}-{parent_dir}-{date_str}.md'
        write_text(dest2, full)
        sz = os.path.getsize(str(dest2))
        results.append({'src': str(rel), 'dest': str(dest2), 'size': sz, 'dup_of': str(dest), 'parent': parent_dir, 'status': 'ok'})
    else:
        write_text(dest, full)
        sz = os.path.getsize(str(dest))
        results.append({'src': str(rel), 'dest': str(dest), 'size': sz, 'status': 'ok'})
    
    processed_dirs.add(str(fpath.parent))

total = len(results)
errors = sum(1 for r in results if r.get('status') != 'ok')
dests = set(r['dest'] for r in results)
dups = [r for r in results if 'dup_of' in r]

print(f"Total files: {total}")
print(f"Unique dests: {len(dests)}")
print(f"Duplicates (resolved): {len(dups)}")
print(f"Errors: {errors}")

# Summary by source directory
dirs = {}
for r in results:
    p = Path(r['src']).parent
    d = str(p)
    dirs[d] = dirs.get(d, 0) + 1
print("\nBy directory:")
for d, c in sorted(dirs.items()):
    print(f"  {d}: {c} files")

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
