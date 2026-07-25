#!/usr/bin/env python3
"""batch_templates_v4.py: Final version - fixes dest filenames to include attachment names."""

import os, re, json
from pathlib import Path

STAGING = Path(r"C:\WinClaw_Vault\_staging\contract_mgmt\03_合同模板")
APPROVED = Path(r"C:\WinClaw_Vault\_approved\contract_mgmt")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\template_batch_v4_log.json")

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

def clean_stem(stem, version_label):
    """Clean a filename stem: remove circled, (), 版."""
    s = stem
    for c, n in CIRCLED.items():
        s = s.replace(c, f'{n}-')
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    s = s.replace('版', '').strip().rstrip('-')
    return s

def write_text(path, text):
    with open(str(path), 'w', encoding='utf-8') as f:
        f.write(text)

results = []

for d in sorted(STAGING.iterdir()):
    if not d.is_dir():
        continue
    name = d.name
    
    for sd in sorted(d.iterdir()):
        files = []
        if sd.is_dir():
            files = [f for f in sd.iterdir() if f.suffix.lower() == '.md']
        else:
            continue  # skip root files here, handle separately
        
        for fpath in files:
            content = open(str(fpath), encoding='utf-8').read()
            old_fm, body = extract_fm(content)
            
            # Determine version label
            is_ex = '示例' in sd.name
            vl = '示例版' if is_ex else '制式版'
            dt = old_fm.get('effective_date', '2026-07-10').replace('-', '')
            
            # Get the file's stem and clean it for the dest filename
            stem = fpath.stem
            clean = clean_stem(stem, vl)
            
            # Build dest filename with the original file's stem
            dest = APPROVED / f'template-{clean}-{dt}.md'
            
            # Build new Frontmatter
            new_fm = (
                "---\n"
                f"id: contract-template-{clean}\n"
                f"title: {clean}\n"
                "type: template\n"
                "status: approved\n"
                "owner: contract\n"
                f"created: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
                f"updated: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
                f'tags: ["合同管理", "合同模板", "{clean}", "{vl}"]\n'
                "related: []\n"
                "reviewed_by: system-analyst\n"
                "reviewed_date: 2026-07-24\n"
                "---"
            )
            full = new_fm + '\n' + body
            write_text(dest, full)
            sz = os.path.getsize(str(dest))
            results.append({'src': str(fpath), 'dest': str(dest), 'size': sz, 'status': 'ok'})

# Root files (制式合同编制工作手册.md, etc.)
for fpath in sorted(STAGING.iterdir()):
    if fpath.suffix.lower() != '.md' or fpath.is_dir():
        continue
    if any(c in fpath.name for c in CIRCLED):
        continue
    content = open(str(fpath), encoding='utf-8').read()
    old_fm, body = extract_fm(content)
    dt = old_fm.get('effective_date', '20260710').replace('-', '')
    stem = fpath.stem
    prefix = 'rule' if '手册' in stem else 'note'
    tags = '["合同管理", "工作手册", "制式合同"]' if '手册' in stem else '["合同管理", "制式合同"]'
    new_fm = (
        "---\n"
        f"id: contract-{stem}\n"
        f"title: {stem}\n"
        f"type: {prefix}\n"
        "status: approved\nowner: contract\n"
        f"created: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
        f"updated: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
        f"tags: {tags}\nrelated: []\n"
        "reviewed_by: system-analyst\nreviewed_date: 2026-07-24\n---"
    )
    dest = APPROVED / f'{prefix}-{stem}-{dt}.md'
    write_text(dest, new_fm + '\n' + body)
    sz = os.path.getsize(str(dest))
    results.append({'src': str(fpath), 'dest': str(dest), 'size': sz, 'status': 'ok'})

total = len(results)
errors = sum(1 for r in results if r.get('status') != 'ok')
print(f"Total: {total}, Errors: {errors}")

# Count unique dest filenames
dests = set(r['dest'] for r in results)
print(f"Unique dests: {len(dests)}")
if len(dests) != total:
    print(f"WARNING: {total - len(dests)} duplicate dests!")

# Show first 10 unique filenames
for d in sorted(list(dests))[:10]:
    print(f"  {os.path.basename(d)}")

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
