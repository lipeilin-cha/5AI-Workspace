#!/usr/bin/env python3
"""batch_all_domains.py: Bulk process procurement, bidding, finance domains."""

import os, re, json
from pathlib import Path

DOMAINS = {
    'procurement': Path(r"C:\WinClaw_Vault\_staging\procurement"),
    'bidding': Path(r"C:\WinClaw_Vault\_staging\bidding"),
    'finance': Path(r"C:\WinClaw_Vault\_staging\finance"),
}
APPROVED_BASE = Path(r"C:\WinClaw_Vault\_approved")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\batch_all_domains_log.json")

CIRCLED = {'①':'01','②':'02','③':'03','④':'04','⑤':'05','⑥':'06',
           '⑦':'07','⑧':'08','⑨':'09','⑩':'10','⑪':'11','⑫':'12',
           '⑬':'13','⑭':'14','⑮':'15','⑯':'16'}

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
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path), 'w', encoding='utf-8') as f:
        f.write(text)

def infer_type(stem, domain, path_str):
    """Determine file type for Frontmatter."""
    if '基础库' in path_str or 'KNOWLEDGE' in stem:
        return 'note'
    elif '规则库' in path_str or '法规' in stem or '制度' in path_str:
        return 'rule'
    elif '风险' in stem or '评估' in stem:
        return 'rule'
    elif '审核' in stem or '审查' in stem:
        return 'rule'
    elif '经验库' in path_str:
        return 'note'
    elif '模板' in path_str:
        return 'template'
    elif '培训' in stem:
        return 'note'
    elif 'MOC' in stem or '桥接表' in stem:
        return 'note'
    elif '价格' in stem or '基准' in stem:
        return 'rule'
    else:
        return 'note'

def infer_tags(stem, domain, path_str):
    tags = [domain]
    if '规则库' in path_str:
        tags.append('规则库')
    if '经验库' in path_str:
        tags.append('经验库')
    if '模板' in path_str:
        tags.append('模板')
    if '制度' in path_str or '法规' in path_str:
        tags.append('制度法规')
    if '基础库' in path_str:
        tags.append('基础库')
    if '风险' in stem:
        tags.append('风险评估')
    return json.dumps(tags, ensure_ascii=False)

def clean_stem(stem):
    s = stem
    for c, n in CIRCLED.items():
        s = s.replace(c, f'{n}-')
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    s = s.strip().rstrip('-')
    return s

def process_domain(domain_name, staging_dir):
    approved_dir = APPROVED_BASE / domain_name
    results = []
    
    if not staging_dir.exists():
        return results, 0
    
    # Walk all .md files
    for fpath in sorted(staging_dir.rglob('*.md')):
        content = open(str(fpath), encoding='utf-8').read()
        old_fm, body = extract_fm(content)
        
        stem = fpath.stem
        clean = clean_stem(stem)
        
        # Get date
        dt = old_fm.get('effective_date', '')
        if '-' in dt and len(dt) >= 10:
            date_str = dt[:10]
        elif len(dt) >= 8:
            dt2 = dt.replace('-', '')
            date_str = f"{dt2[:4]}-{dt2[4:6]}-{dt2[6:8]}"
        else:
            date_str = '2026-07-24'
        
        # Owner based on domain
        owner_map = {'procurement': 'purchase', 'bidding': 'bid', 'finance': 'analysis'}
        owner = owner_map.get(domain_name, domain_name)
        
        ftype = infer_type(stem, domain_name, str(fpath))
        tags = infer_tags(stem, domain_name, str(fpath))
        
        # Build dest filename
        dest = approved_dir / f'{ftype}-{clean}-{date_str}.md'
        
        new_fm = (
            "---\n"
            f"id: {domain_name}-{clean}\n"
            f"title: {stem}\n"
            f"type: {ftype}\n"
            "status: approved\n"
            f"owner: {owner}\n"
            f"created: {date_str}\n"
            f"updated: {date_str}\n"
            f"tags: {tags}\n"
            "related: []\n"
            "reviewed_by: system-analyst\n"
            "reviewed_date: 2026-07-24\n"
            "---"
        )
        full = new_fm + '\n' + body
        write_text(dest, full)
        sz = os.path.getsize(str(dest))
        results.append({'src': str(fpath), 'dest': str(dest), 'size': sz, 'status': 'ok'})
    
    return results, len(results)

all_results = {}
grand_total = 0
for d_name, d_path in DOMAINS.items():
    res, count = process_domain(d_name, d_path)
    all_results[d_name] = {'count': count, 'results': res}
    grand_total += count
    print(f"{d_name}: {count} files processed")

print(f"\nGrand total: {grand_total} files")
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.write_text(json.dumps(all_results, ensure_ascii=False, indent=2), encoding='utf-8')
