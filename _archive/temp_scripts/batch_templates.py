#!/usr/bin/env python3
"""batch_templates.py: Process all contract templates in _staging/contract_mgmt/03_合同模板/

Reads each .md template file → strips old Frontmatter → applies naming rules → writes to _approved/contract_mgmt/
"""

import os
import re
import json
import unicodedata
from pathlib import Path

STAGING = Path(r"C:\WinClaw_Vault\_staging\contract_mgmt\03_合同模板")
APPROVED = Path(r"C:\WinClaw_Vault\_approved\contract_mgmt")
LOG_FILE = Path(r"C:\WinClaw_Vault\_staging\temp\template_batch_log.json")

# Circled number mapping (①→01, etc.)
CIRCLED_MAP = {
    '①': '01', '②': '02', '③': '03', '④': '04', '⑤': '05',
    '⑥': '06', '⑦': '07', '⑧': '08', '⑨': '09', '⑩': '10',
    '⑪': '11', '⑫': '12', '⑬': '13', '⑭': '14', '⑮': '15', '⑯': '16',
}

def replace_circled(text):
    """Replace circled numbers with 数字- prefix."""
    for circled, num in CIRCLED_MAP.items():
        if circled in text:
            text = text.replace(circled, f'{num}-')
            return text, num
    return text, None

def clean_filename(name):
    """Clean filename: replace circled numbers, remove （） and 版."""
    # Remove .md extension first
    base = name
    if base.endswith('.md'):
        base = base[:-3]
    
    # Replace circled numbers
    base, num = replace_circled(base)
    
    # Remove Chinese parentheses and their contents
    base = re.sub(r'[（(][^）)]*[）)]', '', base)
    
    # Remove "版" character
    base = base.replace('版', '')
    
    # Remove trailing spaces/hyphens/dots
    base = base.strip().strip('-').strip('.')
    if base.endswith('-'):
        base = base[:-1]
    
    return base, num

def extract_old_frontmatter(content):
    """Extract old Frontmatter fields from content."""
    fm = {}
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if match:
        fm_text = match.group(1)
        for line in fm_text.split('\n'):
            if ':' in line:
                key, _, val = line.partition(':')
                key = key.strip()
                val = val.strip()
                fm[key] = val
        body = content[match.end():]
    else:
        body = content
    return fm, body

def determine_contract_type(folder_name):
    """Determine contract type name from folder name."""
    # Remove circled number prefix
    name = folder_name
    for circled in CIRCLED_MAP.keys():
        name = name.replace(circled, '')
    name = name.replace('合同', '').strip()
    return name

def build_new_frontmatter(folder_name, subfolder_name, old_fm, body):
    """Build new 11-field Frontmatter."""
    # Determine contract type
    contract_type = determine_contract_type(folder_name)
    
    # Determine version
    is_示例 = '示例' in subfolder_name if subfolder_name else False
    version_label = '示例版' if is_示例 else '制式版'
    
    # Get effective date from old Frontmatter
    eff_date = old_fm.get('effective_date', '2026-07-10',)
    
    # Build title based on folder and version
    clean_type = contract_type.replace('（', '').replace('）', '')
    title = f'{clean_type}合同（{version_label}）'
    
    # Build tags
    tags = ['合同管理', '合同模板', clean_type, version_label]
    
    # Build ID
    id_val = f'contract-template-{clean_type}-{version_label}'
    
    new_fm = {
        'id': id_val,
        'title': title,
        'type': 'template',
        'status': 'approved',
        'owner': 'contract',
        'created': eff_date,
        'updated': eff_date,
        'tags': json.dumps(tags, ensure_ascii=False),
        'related': [],
        'reviewed_by': 'system-analyst',
        'reviewed_date': '2026-07-24',
    }
    
    # Build Frontmatter string
    lines = ['---']
    for k, v in new_fm.items():
        if isinstance(v, list):
            lines.append(f'{k}: []')
        elif isinstance(v, str) and v.startswith('['):
            lines.append(f'{k}: {v}')
        else:
            lines.append(f'{k}: {v}')
    lines.append('---')
    lines.append('')
    
    return '\n'.join(lines)

def build_dest_filename(folder_name, subfolder_name, old_fm):
    """Build destination filename following naming rules."""
    base_dir_name = folder_name
    # Replace circled numbers
    for circled, num in CIRCLED_MAP.items():
        base_dir_name = base_dir_name.replace(circled, f'{num}-')
    base_dir_name = base_dir_name.rstrip('-')
    
    # version label
    is_示例 = '示例' in subfolder_name if subfolder_name else False
    version_label = '示例版' if is_示例 else '制式版'
    
    # Date
    date = old_fm.get('effective_date', '20260710').replace('-', '')
    
    filename = f'template-{base_dir_name}-{version_label}-{date}.md'
    return filename

def process_file(file_path, folder_name, subfolder_name):
    """Process one template file."""
    try:
        content = file_path.read_text(encoding='utf-8')
    except Exception as e:
        return {'path': str(file_path), 'status': 'error', 'error': str(e)}
    
    old_fm, body = extract_old_frontmatter(content)
    
    # Build new Frontmatter
    new_fm = build_new_frontmatter(folder_name, subfolder_name, old_fm, body)
    
    # Build dest filename
    dest_name = build_dest_filename(folder_name, subfolder_name, old_fm)
    dest_path = APPROVED / dest_name
    
    # Write output (don't preserve body here to be safe - flag it)
    full_content = new_fm + '\n' + body
    
    try:
        dest_path.write_text(full_content, encoding='utf-8')
    except Exception as e:
        return {'path': str(file_path), 'dest': str(dest_path), 'status': 'error', 'error': str(e)}
    
    return {
        'path': str(file_path),
        'dest': str(dest_path),
        'status': 'approved',
        'size': os.path.getsize(dest_path),
        'old_id': old_fm.get('id', 'unknown'),
        'new_id': f'contract-template-{determine_contract_type(folder_name)}-{"示例版" if "示例" in (subfolder_name or "") else "制式版"}',
    }

def main():
    results = {'processed': [], 'errors': [], 'summary': {}}
    
    # Process the 16 contract type directories
    for contract_dir in sorted(STAGING.iterdir()):
        if not contract_dir.is_dir():
            continue
        
        folder_name = contract_dir.name
        
        # Skip non-template directories
        if not any(c in CIRCLED_MAP for c in folder_name) and folder_name != '安全生产管理协议':
            continue
        
        # For main contract types (①-⑯)
        if any(c in CIRCLED_MAP for c in folder_name):
            for subdir in sorted(contract_dir.iterdir()):
                if not subdir.is_dir():
                    continue
                subfolder_name = subdir.name
                for file_path in sorted(subdir.iterdir()):
                    if file_path.suffix.lower() == '.md':
                        result = process_file(file_path, folder_name, subfolder_name)
                        results['processed'].append(result)
                        if result['status'] == 'error':
                            results['errors'].append(result)
        
        # 安全生产管理协议 (special case - no circled number)
        elif folder_name == '安全生产管理协议':
            for file_path in sorted(contract_dir.iterdir()):
                if file_path.suffix.lower() == '.md':
                    # Determine subfolder_name from file name
                    fname = file_path.stem
                    is_example = '示例' in fname
                    subfolder_name = '示例版' if is_example else '制式版'
                    result = process_file(file_path, folder_name, subfolder_name)
                    results['processed'].append(result)
                    if result['status'] == 'error':
                        results['errors'].append(result)
    
    # Also process root-level .md files in 03_合同模板/ (制式合同编制工作手册.md)
    for file_path in sorted(STAGING.iterdir()):
        if file_path.suffix.lower() == '.md' and not any(c in file_path.name for c in CIRCLED_MAP):
            # Process as a note/rule
            content = file_path.read_text(encoding='utf-8')
            old_fm, body = extract_old_frontmatter(content)
            
            date = old_fm.get('effective_date', '20260710').replace('-', '')
            name_stem = file_path.stem
            
            # Determine type
            if '工作手册' in name_stem or '手册' in name_stem:
                ftype = 'rule'
                prefix = 'rule'
                tags = '["合同管理", "工作手册", "制式合同"]'
            else:
                ftype = 'note'
                prefix = 'note'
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
            
            full = new_fm + '\n' + body
            dest = APPROVED / f'{prefix}-{name_stem}-{date}.md'
            dest.write_text(full, encoding='utf-8')
            
            results['processed'].append({
                'path': str(file_path),
                'dest': str(dest),
                'status': 'approved',
                'size': os.path.getsize(dest),
            })
    
    # Summary
    total = len(results['processed'])
    errors = len(results['errors'])
    results['summary'] = {
        'total': total,
        'errors': errors,
        'success': total - errors,
    }
    
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Done. Processed: {total}, Errors: {errors}")

if __name__ == '__main__':
    main()
