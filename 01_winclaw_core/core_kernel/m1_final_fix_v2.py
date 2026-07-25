# Reset: 正确修复所有问题
# 1. trust_level 缺失补全
# 2. version 缺失补全
# 3. ID-Type 一致性修正

import os
import re
import datetime

root = r'C:\WinClaw_Vault\_approved'

stats = {
    'step1_mod': 0, 'step1_ver': 0,
    'step2_mod': 0, 'step2_ver': 0,
    'step3_fixed': 0, 'step3_skipped': 0, 'step3_errors': 0
}

domain_map = {
    'contract_mgmt': 'contract',
    'procurement': 'purchase',
    'bidding': 'bid',
    'finance': 'finance'
}

sub_dir_map = {
    '01_基础库': 'entity',
    '02_规则库': 'rule',
    '03_经验库': 'case',
    '04_模板': 'template',
    '05_制度法规': 'reg'
}

def verify_file(fpath, field):
    """回读验证字段是否存在"""
    try:
        with open(fpath, 'r', encoding='utf-8') as f:
            return field in f.read()
    except:
        return False

# === Step 1: trust_level ===
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            if 'trust_level:' in content:
                continue
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if m:
                fm_end = m.end()
                new_content = content[:fm_end-1] + '\ntrust_level: L1' + content[fm_end-1:]
            else:
                fm = '---\nid: \ntype: \nversion: v1.0\neffective_date: \ntrust_level: L1\n---\n'
                new_content = fm + content
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            stats['step1_mod'] += 1
            if verify_file(fpath, 'trust_level:'):
                stats['step1_ver'] += 1
        except:
            pass

# === Step 2: version ===
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if m:
                fm = m.group(1)
                if 'version:' in fm:
                    continue
                fm_end = m.end()
                new_content = content[:fm_end-1] + '\nversion: "1.0"' + content[fm_end-1:]
                with open(fpath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                stats['step2_mod'] += 1
                if verify_file(fpath, 'version:'):
                    stats['step2_ver'] += 1
        except:
            pass

# === Step 3: ID-Type 一致性修正 ===
# 收集所有文件
all_files = []
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            all_files.append((fpath, fname, content))
        except:
            pass

for fpath, fname, content in all_files:
    try:
        m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
        if not m:
            stats['step3_skipped'] += 1
            continue
        
        fm = m.group(1)
        
        # 提取 id 和 type
        current_id = ''
        current_type = ''
        id_line_idx = None
        type_line_idx = None
        
        for i, line in enumerate(fm.split('\n')):
            stripped = line.strip()
            if stripped.startswith('id:'):
                current_id = stripped[3:].strip().strip('"').strip("'")
                id_line_idx = i
            if stripped.startswith('type:'):
                current_type = stripped[5:].strip().strip('"').strip("'")
                type_line_idx = i
        
        if not current_type or not current_id:
            stats['step3_skipped'] += 1
            continue
        
        # 判断正确类型
        rel_path = os.path.relpath(fpath, root)
        parts = rel_path.split(os.sep)
        domain = parts[0] if parts else 'other'
        sub_dir = parts[1] if len(parts) > 1 else ''
        
        # 子目录优先映射
        if sub_dir in sub_dir_map:
            expected_type = sub_dir_map[sub_dir]
        else:
            expected_type = 'knowledge'
        
        if current_type == expected_type:
            # 类型正确，但 id 前缀可能不对
            # 检查 id 前缀
            id_prefix = current_id.split('-')[0] if '-' in current_id else current_id
            valid_prefixes = ['entity', 'rule', 'case', 'template', 'reg', 'sop', 'doc', 'knowledge']
            if id_prefix in valid_prefixes and id_prefix != expected_type:
                # 需要修正 id
                lines = fm.split('\n')
                if id_line_idx is not None:
                    lines[id_line_idx] = f'id: {expected_type}-{current_id}'
                    new_fm = '\n'.join(lines)
                    new_content = content[:m.start()] + new_fm + '\n---\n' + content[m.end():]
                    with open(fpath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    stats['step3_fixed'] += 1
            continue
        
        # 类型不匹配，需要修正
        lines = fm.split('\n')
        if type_line_idx is not None:
            lines[type_line_idx] = f'type: {expected_type}'
        new_fm = '\n'.join(lines)
        
        # 同步修正 id 前缀
        domain_code = domain_map.get(domain, domain)
        id_prefix = current_id.split('-')[0] if '-' in current_id else current_id
        valid_prefixes = ['entity', 'rule', 'case', 'template', 'reg', 'sop', 'doc', 'knowledge']
        if id_prefix in valid_prefixes and id_prefix != expected_type:
            if id_line_idx is not None:
                lines[id_line_idx] = f'id: {expected_type}-{current_id[len(id_prefix):]}' if len(current_id) > len(id_prefix) else f'id: {expected_type}-{current_id}'
        
        new_content = content[:m.start()] + '\n'.join(lines) + '\n---\n' + content[m.end():]
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        stats['step3_fixed'] += 1
        
    except Exception as e:
        stats['step3_errors'] += 1

print(f'=== Step 1: trust_level ===')
print(f'修改: {stats["step1_mod"]}, 验证通过: {stats["step1_ver"]}')
print(f'=== Step 2: version ===')
print(f'修改: {stats["step2_mod"]}, 验证通过: {stats["step2_ver"]}')
print(f'=== Step 3: ID-Type 一致性 ===')
print(f'修正: {stats["step3_fixed"]}, 跳过: {stats["step3_skipped"]}, 错误: {stats["step3_errors"]}')
print(f'=== 总计 ===')
print(f'总共修改: {stats["step1_mod"] + stats["step2_mod"] + stats["step3_fixed"]} 个文件')