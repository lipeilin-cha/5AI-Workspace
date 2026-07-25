# P0: 批量补全 trust_level 字段
# 扫描 _approved/ 下所有 .md 文件，缺失 trust_level 的添加 trust_level: L1

import os
import re

root = r'C:\WinClaw_Vault\_approved'
modified_count = 0
error_count = 0

for dirpath, dirs, files in os.walk(root):
    dirs.sort()
    for fname in sorted(files):
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check if trust_level exists
            if 'trust_level:' not in content:
                # Find YAML frontmatter delimiter
                m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
                if m:
                    fm = m.group(1)
                    # Insert trust_level after ---
                    new_content = content[:m.end()] + 'trust_level: L1\n' + content[m.end():]
                    with open(fpath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    modified_count += 1
                    print(f'OK: {os.path.relpath(fpath, root)}')
                else:
                    # No frontmatter, create one
                    print(f'CREATE_FM: {os.path.relpath(fpath, root)}')
                    error_count += 1
        except Exception as e:
            print(f'ERR: {fpath} - {e}')
            error_count += 1

# Verify
verify_count = 0
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            if 'trust_level:' not in content:
                verify_count += 1
        except:
            verify_count += 1

print(f'\n===== P0 完成 =====')
print(f'修改文件数: {modified_count}')
print(f'验证缺失数: {verify_count}')
print(f'错误数: {error_count}')