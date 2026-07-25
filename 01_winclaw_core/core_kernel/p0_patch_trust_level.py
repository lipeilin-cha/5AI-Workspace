# P0: 批量补全 trust_level 字段
import os
import re

root = r'C:\WinClaw_Vault\_approved'
modified = 0
errors = []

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
                fm_end = 0
            
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            modified += 1
        except Exception as e:
            errors.append(f'{fpath}: {e}')

verify_missing = 0
total = 0
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        total += 1
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                if 'trust_level:' not in f.read():
                    verify_missing += 1
        except:
            verify_missing += 1

print(f'修改: {modified}')
print(f'验证缺失: {verify_missing}')
print(f'总文件: {total}')
if errors:
    print(f'错误: {len(errors)}')
    for e in errors[:3]:
        print(f'  {e}')