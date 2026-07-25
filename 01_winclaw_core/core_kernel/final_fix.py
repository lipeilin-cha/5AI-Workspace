# Final: Fix version + trust_level
import os, re

root = r'C:\WinClaw_Vault\_approved'
fixed_version = 0
missing_trust = 0

files_needing_version = [
    r'C:\WinClaw_Vault\_approved\contract_mgmt\05_制度法规\北京排水集团_合同法律风险防范手册-2025.md',
    r'C:\WinClaw_Vault\_approved\contract_mgmt\05_制度法规\合同法律风险防范培训_第一期.md',
    r'C:\WinClaw_Vault\_approved\contract_mgmt\05_制度法规\合同法律风险防范培训_第二期.md',
    r'C:\WinClaw_Vault\_approved\procurement\采购价格基准库.md'
]

for fpath in files_needing_version:
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if m:
        insert_pos = m.end() - 1
        new_content = content[:insert_pos] + '\nversion: "1.0"' + content[insert_pos:]
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        fixed_version += 1
        # Verify
        with open(fpath, 'r', encoding='utf-8') as f:
            verify = f.read()
        print(f'OK: {os.path.relpath(fpath, root)} -> version={verify[m.end():m.end()+20]}')

print(f'Fix version: {fixed_version}')
# Check trust_level
missing_trust = 0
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
                    missing_trust += 1
        except:
            missing_trust += 1
print(f'trust_level missing: {missing_trust}/{total}')
