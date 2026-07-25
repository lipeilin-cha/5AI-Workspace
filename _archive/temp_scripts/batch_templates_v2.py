#!/usr/bin/env python3
"""batch_templates_v2.py: Reprocess contract templates with fixed Frontmatter extraction.

Fix: extract ONLY the first ---...--- block (YAML Frontmatter), not subsequent --- separators.
"""

import os
import re
import json
from pathlib import Path

STAGING = Path(r"C:\WinClaw_Vault\_staging\contract_mgmt\03_合同模板")
APPROVED = Path(r"C:\WinClaw_Vault\_approved\contract_mgmt")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\template_batch_v2_log.json")

CIRCLED_MAP = {
    '①': '01', '②': '02', '③': '03', '④': '04', '⑤': '05',
    '⑥': '06', '⑦': '07', '⑧': '08', '⑨': '09', '⑩': '10',
    '⑪': '11', '⑫': '12', '⑬': '13', '⑭': '14', '⑮': '15', '⑯': '16',
}

def extract_frontmatter_and_body(content):
    """Extract Frontmatter ONLY from the first ---...--- block.
    Returns (frontmatter_dict, body_text).
    """
    content_stripped = content.lstrip('\ufeff')  # strip BOM
    
    if not content_stripped.startswith('---'):
        return {}, content_stripped
    
    # Find end of first --- block
    rest = content_stripped[3:]  # skip opening ---
    end_idx = rest.find('\n---')
    if end_idx == -1:
        return {}, content_stripped
    
    fm_text = rest[:end_idx].strip()
    body = rest[end_idx + 4:]  # skip \n--- (4 chars: \n, -, -, -)
    
    # Parse YAML-like Frontmatter
    fm = {}
    for line in fm_text.split('\n'):
        line = line.strip()
        if ':' in line:
            key, _, val = line.partition(':')
            fm[key.strip()] = val.strip()
    
    return fm, body

def determine_contract_type(folder_name):
    name = folder_name
    for circled in CIRCLED_MAP.keys():
        name = name.replace(circled, '')
    name = name.replace('合同', '').strip()
    return name

def build_new_fm(folder_name, subfolder_name, old_fm):
    contract_type = determine_contract_type(folder_name)
    is_shili = '示例' in subfolder_name if subfolder_name else False
    version_label = '示例版' if is_shili else '制式版'
    eff_date = old_fm.get('effective_date', '2026-07-10')
    clean_type = contract_type.replace('（', '').replace('）', '')
    title = f'{clean_type}合同（{version_label}）'
    tags = ['合同管理', '合同模板', clean_type, version_label]
    return f"""---
id: contract-template-{clean_type}-{version_label}
title: {title}
type: template
status: approved
owner: contract
created: {eff_date}
updated: {eff_date}
tags: {json.dumps(tags, ensure_ascii=False)}
related: []
reviewed_by: system-analyst
reviewed_date: 2026-07-24
---"""

def build_dest_name(folder_name, subfolder_name, old_fm):
    base = folder_name
    for circled, num in CIRCLED_MAP.items():
        base = base.replace(circled, f'{num}-')
    base = base.rstrip('-')
    is_shili = '示例' in subfolder_name if subfolder_name else False
    version_label = '示例版' if is_shili else '制式版'
    date = old_fm.get('effective_date', '20260710').replace('-', '')
    return f'template-{base}-{version_label}-{date}.md'

def process_file(file_path, folder_name, subfolder_name):
    content = file_path.read_text(encoding='utf-8')
    old_fm, body = extract_frontmatter_and_body(content)
    new_fm = build_new_fm(folder_name, subfolder_name, old_fm)
    dest_name = build_dest_name(folder_name, subfolder_name, old_fm)
    dest_path = APPROVED / dest_name
    full = new_fm + '\n' + body
    try:
        dest_path.write_text(full, encoding='utf-8')
    except Exception as e:
        return {'path': str(file_path), 'dest': str(dest_path), 'status': 'error', 'error': str(e)}
    
    ct = determine_contract_type(folder_name)
    vl = '示例版' if '示例' in (subfolder_name or '') else '制式版'
    return {
        'path': str(file_path), 'dest': str(dest_path), 'status': 'approved',
        'size': os.path.getsize(dest_path), 'old_id': old_fm.get('id', 'unknown'),
        'new_id': f'contract-template-{ct}-{vl}',
    }

def main():
    results = {'processed': [], 'errors': [], 'summary': {}}
    
    for contract_dir in sorted(STAGING.iterdir()):
        if not contract_dir.is_dir():
            continue
        folder_name = contract_dir.name
        
        has_circled = any(c in CIRCLED_MAP for c in folder_name)
        
        # ①-⑯ contract types
        if has_circled:
            for subdir in sorted(contract_dir.iterdir()):
                if not subdir.is_dir():
                    continue
                for file_path in sorted(subdir.iterdir()):
                    if file_path.suffix.lower() == '.md':
                        r = process_file(file_path, folder_name, subdir.name)
                        results['processed'].append(r)
                        if r['status'] == 'error':
                            results['errors'].append(r)
        
        # 安全生产管理协议 (no circled numbers)
        elif folder_name == '安全生产管理协议':
            for file_path in sorted(contract_dir.iterdir()):
                if file_path.suffix.lower() == '.md':
                    fname = file_path.stem
                    is_example = '示例' in fname
                    subfolder_name = '示例版' if is_example else '制式版'
                    r = process_file(file_path, folder_name, subfolder_name)
                    results['processed'].append(r)
                    if r['status'] == 'error':
                        results['errors'].append(r)
    
    # Root files
    for file_path in sorted(STAGING.iterdir()):
        if file_path.suffix.lower() == '.md' and not any(c in file_path.name for c in CIRCLED_MAP):
            content = file_path.read_text(encoding='utf-8')
            old_fm, body = extract_frontmatter_and_body(content)
            date = old_fm.get('effective_date', '20260710').replace('-', '')
            name_stem = file_path.stem
            if '手册' in name_stem:
                ftype, prefix = 'rule', 'rule'
                tags = '["合同管理", "工作手册", "制式合同"]'
            else:
                ftype, prefix = 'note', 'note'
                tags = '["合同管理", "制式合同"]'
            new_fm = f"""---
id: contract-{name_stem}
title: {name_stem}
type: {ftype}
status: approved
owner: contract
created: {date}
updated: {date}
tags: {tags}
related: []
reviewed_by: system-analyst
reviewed_date: 2026-07-24
---"""
            dest = APPROVED / f'{prefix}-{name_stem}-{date}.md'
            dest.write_text(new_fm + '\n' + body, encoding='utf-8')
            results['processed'].append({
                'path': str(file_path), 'dest': str(dest), 'status': 'approved',
                'size': os.path.getsize(dest),
            })
    
    # Summary
    results['summary'] = {
        'total': len(results['processed']),
        'errors': len(results['errors']),
        'success': len(results['processed']) - len(results['errors']),
    }
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Done. Processed: {results['summary']['total']}, Errors: {results['summary']['errors']}")

if __name__ == '__main__':
    main()
