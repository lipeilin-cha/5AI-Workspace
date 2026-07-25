# M1 Patch Generator - v1.3
# 生成 id + effective_date 补全提案（仅生成，严禁写入原文件）

import os
import re
import datetime

root = r'C:\WinClaw_Vault\_approved'
proposals = []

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

def chinese_to_initial(name):
    ascii_part = re.sub(r'[^\u4e00-\u9fffA-Za-z]', '', name)
    if not ascii_part:
        return 'file'
    initials = []
    for ch in ascii_part:
        initials.append(ch)
    return ''.join(initials[:6]).lower()

def get_effective_date(filepath):
    try:
        stat = os.stat(filepath)
        ctime = datetime.datetime.fromtimestamp(stat.st_ctime)
        return ctime.strftime('%Y-%m-%d')
    except:
        return '2026-07-25'

for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            fm = m.group(1) if m else ''
            
            rel_path = os.path.relpath(dirpath, root)
            parts = rel_path.split(os.sep)
            domain = parts[0] if parts else 'other'
            sub_dir = parts[1] if len(parts) > 1 else ''
            
            missing_id = 'id:' not in fm
            missing_effective = 'effective_date:' not in fm
            
            if missing_id or missing_effective:
                effective_date = get_effective_date(fpath)
                
                if sub_dir in sub_dir_map:
                    type_code = sub_dir_map[sub_dir]
                else:
                    type_code = 'doc'
                
                domain_code = domain_map.get(domain, domain)
                name_initial = chinese_to_initial(fname.replace('.md', ''))
                if len(name_initial) > 8:
                    name_initial = name_initial[:8]
                
                proposed_id = f'{type_code}-{domain_code}-{name_initial}-{effective_date.replace("-", "")}'
                
                business_line = ''
                if 'business_line:' in fm:
                    bm = re.search(r'business_line:\s*[\'"]?([^\s\'"]+)', fm)
                    if bm:
                        business_line = bm.group(1)
                
                proposals.append({
                    'file': os.path.relpath(fpath, root),
                    'domain': domain,
                    'sub_dir': sub_dir,
                    'proposed_id': proposed_id,
                    'effective_date': effective_date,
                    'missing_id': missing_id,
                    'missing_effective': missing_effective,
                    'business_line': business_line
                })
        except Exception as e:
            pass

total = len(proposals)
domain_counts = {}
for p in proposals:
    d = p['domain']
    if d not in domain_counts:
        domain_counts[d] = 0
    domain_counts[d] += 1

# Build markdown report
report_lines = []
report_lines.append('# M1 字段补全提案')
report_lines.append('')
report_lines.append('## 概要')
report_lines.append('- **生成日期**: 2026-07-25')
report_lines.append(f'- **待补全文件**: {total}')
report_lines.append(f'- **文件总数**: 462')
report_lines.append('')
report_lines.append('## 按业务域统计')
report_lines.append('')
report_lines.append('| 业务域 | 待补全文件数 | 占比 |')
report_lines.append('|--------|------------|------|')
for d, c in sorted(domain_counts.items()):
    report_lines.append(f'| {d} | {c} | {c/total*100:.1f}% |')
report_lines.append('')
report_lines.append('## 补全规则')
report_lines.append('')
report_lines.append('### id 格式')
report_lines.append('`[type]-[domain]-[name]-[date]`')
report_lines.append('')
report_lines.append('| 参数 | 来源 | 示例 |')
report_lines.append('|------|------|------|')
report_lines.append('| type | 子目录映射 | entity/rule/case/template/reg |')
report_lines.append('| domain | 一级目录映射 | contract/purchase/bid/finance |')
report_lines.append('| name | 文件名中文缩写（6位） | 根据实际文件名生成 |')
report_lines.append('| date | Windows 创建日期 | 20260723 |')
report_lines.append('')
report_lines.append('### effective_date')
report_lines.append('Windows 文件创建日期，格式 YYYY-MM-DD')
report_lines.append('')
report_lines.append('## 完整提案清单')
report_lines.append('')

# Group by domain
domains = sorted(set(p['domain'] for p in proposals))
for domain in domains:
    domain_props = [p for p in proposals if p['domain'] == domain]
    report_lines.append(f'### {domain} ({len(domain_props)} 个文件)')
    report_lines.append('')
    report_lines.append('| 文件路径 | 建议 ID | 生效日期 | 缺失字段 |')
    report_lines.append('|----------|---------|----------|----------|')
    for p in sorted(domain_props, key=lambda x: x['file']):
        missing = []
        if p['missing_id']: missing.append('id')
        if p['missing_effective']: missing.append('effective_date')
        report_lines.append('| ' + p['file'] + ' | ' + p['proposed_id'] + ' | ' + p['effective_date'] + ' | ' + ', '.join(missing) + ' |')
    report_lines.append('')

report_lines.append('## 说明')
report_lines.append('')
report_lines.append('1. 本提案为只读输出，未修改任何原文件')
report_lines.append('2. 请老板审阅后批示：批准/修改/拒绝')
report_lines.append('3. 批准后由 AI 执行批量写入')
report_lines.append('')

output_path = r'C:\WinClaw_Vault\_staging\m1_patch_proposal_20260725.md'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

print(f'提案已生成: {output_path}')
print(f'文件数: {total}')
for d, c in sorted(domain_counts.items()):
    print(f'  {d}: {c}')