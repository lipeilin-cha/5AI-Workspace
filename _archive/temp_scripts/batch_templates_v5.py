#!/usr/bin/env python3
"""batch_templates_v5.py: Fix attachment name collision between 制式版 and 示例版."""

import os, re, json
from pathlib import Path

STAGING = Path(r"C:\WinClaw_Vault\_staging\contract_mgmt\03_合同模板")
APPROVED = Path(r"C:\WinClaw_Vault\_approved\contract_mgmt")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\template_batch_v5_log.json")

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

def clean_name(s):
    """Remove circled numbers, parentheses."""
    for c, n in CIRCLED.items():
        s = s.replace(c, f'{n}-')
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    s = s.strip().rstrip('-')
    return s

def write_text(path, text):
    with open(str(path), 'w', encoding='utf-8') as f:
        f.write(text)

results = []

for d in sorted(STAGING.iterdir()):
    if not d.is_dir():
        continue
    name = d.name
    folder_clean = clean_name(name)
    
    for sd in sorted(d.iterdir()):
        if not sd.is_dir():
            continue
        
        # Determine version label from subdirectory name
        is_ex = '示例' in sd.name
        version_dir = '示例' if is_ex else '制式'  # shorter, no 版
        
        files = sorted([f for f in sd.iterdir() if f.suffix.lower() == '.md'])
        for fpath in files:
            content = open(str(fpath), encoding='utf-8').read()
            old_fm, body = extract_fm(content)
            dt = old_fm.get('effective_date', '2026-07-10').replace('-', '')
            stem = fpath.stem
            
            # Clean the stem (remove circled, parentheses)
            stem_clean = clean_name(stem)
            
            # Build dest: template-{folder_clean}-{version_dir}-{stem_extra}-{date}.md
            # Where stem_extra is only if it's not the main template file
            # Main file pattern: starts with the circled number
            is_main = any(stem.startswith(c) for c in CIRCLED.keys())
            
            if is_main:
                # Main contract template: template-{folder_clean}-{version_dir}-{date}.md
                dest_name = f'template-{folder_clean}-{version_dir}-{dt}.md'
            else:
                # Attachment: template-{folder_clean}-{stem_clean}-{version_dir}-{dt}.md
                dest_name = f'template-{folder_clean}-{stem_clean}-{version_dir}-{dt}.md'
            
            dest = APPROVED / dest_name
            
            # Build Frontmatter with version in title
            version_title = '示例版' if is_ex else '制式版'
            new_fm = (
                "---\n"
                f"id: contract-template-{stem_clean}-{version_dir}\n"
                f"title: {stem_clean}\n"
                "type: template\n"
                "status: approved\n"
                "owner: contract\n"
                f"created: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
                f"updated: {dt[:4]}-{dt[4:6]}-{dt[6:8]}\n"
                f'tags: ["合同管理", "合同模板", "{folder_clean}", "{version_title}"]\n'
                "related: []\n"
                "reviewed_by: system-analyst\n"
                "reviewed_date: 2026-07-24\n"
                "---"
            )
            full = new_fm + '\n' + body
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
dests = set(r['dest'] for r in results)
print(f"Total: {total}, Unique: {len(dests)}")
if len(dests) != total:
    print(f"WARNING: {total - len(dests)} DUPLICATES, check logic!")

print("\nSample dests (first 20):")
for d in sorted(list(dests))[:20]:
    sz = os.path.getsize(d)
    print(f"  {os.path.basename(d)} ({sz} bytes)")

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
LOG_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
