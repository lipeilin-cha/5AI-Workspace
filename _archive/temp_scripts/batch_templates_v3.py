#!/usr/bin/env python3
"""batch_templates_v3.py: Process contract templates with correct write logic."""

import os, re, json
from pathlib import Path

STAGING = Path(r"C:\WinClaw_Vault\_staging\contract_mgmt\03_合同模板")
APPROVED = Path(r"C:\WinClaw_Vault\_approved\contract_mgmt")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\template_batch_v3_log.json")

CIRCLED = {'①':'01','②':'02','③':'03','④':'04','⑤':'05','⑥':'06',
           '⑦':'07','⑧':'08','⑨':'09','⑩':'10','⑪':'11','⑫':'12',
           '⑬':'13','⑭':'14','⑮':'15','⑯':'16'}

def extract_fm(content):
    """Strip first --- Frontmatter block only."""
    if not content.startswith('---'):
        return {}, content
    rest = content[3:]
    idx = rest.find('\n---')
    if idx == -1:
        return {}, content
    fm_text = rest[:idx].strip()
    body = rest[idx+4:]
    fm = {}
    for line in fm_text.split('\n'):
        if ':' in line:
            k, _, v = line.partition(':')
            fm[k.strip()] = v.strip()
    return fm, body

def write_text(path, text):
    """Write text via open() for reliable encoding."""
    with open(str(path), 'w', encoding='utf-8') as f:
        f.write(text)

results = []

for d in sorted(STAGING.iterdir()):
    if not d.is_dir():
        continue
    name = d.name
    
    for sd in sorted(d.iterdir()):
        if not sd.is_dir() and sd.suffix.lower() != '.md':
            continue
        if sd.is_dir():
            files = [f for f in sd.iterdir() if f.suffix.lower() == '.md']
        else:
            files = [sd]
        
        for fpath in files:
            content = open(str(fpath), encoding='utf-8').read()
            old_fm, body = extract_fm(content)
            
            # Build clean contract type name
            ct = name
            for c, n in CIRCLED.items():
                ct = ct.replace(c, f'{n}-')
            ct = ct.rstrip('-').replace('合同', '').strip()
            
            is_ex = '示例' in (sd.name if sd.is_dir() else fpath.stem)
            vl = '示例版' if is_ex else '制式版'
            dt = old_fm.get('effective_date', '2026-07-10').replace('-', '')
            
            new_fm = (
                "---\n"
                f"id: contract-template-{ct}-{vl}\n"
                f"title: {ct}合同（{vl}）\n"
                "type: template\n"
                "status: approved\n"
                "owner: contract\n"
                f"created: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
                f"updated: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
                f'tags: ["合同管理", "合同模板", "{ct}", "{vl}"]\n'
                "related: []\n"
                "reviewed_by: system-analyst\n"
                "reviewed_date: 2026-07-24\n"
                "---"
            )
            full = new_fm + '\n' + body
            
            dest = APPROVED / f'template-{name.replace(chr(65288),"").replace(chr(65289),"")}-{vl}-{dt}.md'
            # Better: use CIRCLED replacement
            dest_name = name
            for c, n in CIRCLED.items():
                dest_name = dest_name.replace(c, f'{n}-')
            dest_name = dest_name.rstrip('-')
            dest = APPROVED / f'template-{dest_name}-{vl}-{dt}.md'
            
            write_text(dest, full)
            sz = os.path.getsize(str(dest))
            results.append({'src': str(fpath), 'dest': str(dest), 'size': sz, 'status': 'ok'})

# Root files
for fpath in sorted(STAGING.iterdir()):
    if fpath.suffix.lower() != '.md' or fpath.is_dir():
        continue
    if any(c in fpath.name for c in CIRCLED):
        continue
    content = open(str(fpath), encoding='utf-8').read()
    old_fm, body = extract_fm(content)
    dt = old_fm.get('effective_date', '20260710').replace('-', '')
    stem = fpath.stem
    if '手册' in stem:
        prefix = 'rule'
        tags = '["合同管理", "工作手册", "制式合同"]'
    else:
        prefix = 'note'
        tags = '["合同管理", "制式合同"]'
    new_fm = (
        "---\n"
        f"id: contract-{stem}\n"
        f"title: {stem}\n"
        f"type: {prefix}\n"
        "status: approved\n"
        "owner: contract\n"
        f"created: {dt}\n"
        f"updated: {dt}\n"
        f"tags: {tags}\n"
        "related: []\n"
        "reviewed_by: system-analyst\n"
        "reviewed_date: 2026-07-24\n"
        "---"
    )
    dest = APPROVED / f'{prefix}-{stem}-{dt}.md'
    write_text(dest, new_fm + '\n' + body)
    sz = os.path.getsize(str(dest))
    results.append({'src': str(fpath), 'dest': str(dest), 'size': sz, 'status': 'ok'})

# Report
total = len(results)
errors = sum(1 for r in results if r.get('status') != 'ok')
print(f"Processed: {total}, Errors: {errors}")
big = [r for r in results if r['size'] > 5000]
small = [r for r in results if r['size'] <= 5000]
print(f"  Large files (>5KB): {len(big)}")
print(f"  Small files (<=5KB): {len(small)}")
# Show a few sample sizes
for r in results[:5]:
    print(f"  {os.path.basename(r['dest'])}: {r['size']} bytes")

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
