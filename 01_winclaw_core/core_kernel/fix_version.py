# Fix version placement for 4 files
import os, re

files = [
    r'C:\WinClaw_Vault\_approved\contract_mgmt\05_制度法规\北京排水集团_合同法律风险防范手册-2025.md',
    r'C:\WinClaw_Vault\_approved\contract_mgmt\05_制度法规\合同法律风险防范培训_第一期.md',
    r'C:\WinClaw_Vault\_approved\contract_mgmt\05_制度法规\合同法律风险防范培训_第二期.md',
    r'C:\WinClaw_Vault\_approved\procurement\采购价格基准库.md'
]

for fpath in files:
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Match frontmatter
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not m:
        print(f'NO_FM: {fpath}')
        continue
    
    fm = m.group(1)
    
    if 'version:' in fm:
        print(f'ALREADY_OK: {os.path.basename(fpath)}')
        continue
    
    # Remove version from outside frontmatter if present
    after = content[m.end():]
    if 'version:' in after:
        pos = after.find('version:')
        line_end = after.find('\n', pos)
        if line_end >= 0:
            after_clean = after[:pos] + after[line_end+1:]
        else:
            after_clean = after[:pos]
    else:
        after_clean = after
    
    # Insert version INSIDE frontmatter
    new_fm = fm + '\nversion: "1.0"'
    new_content = '---\n' + new_fm + '\n---\n' + after_clean
    
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    # Verify
    with open(fpath, 'r', encoding='utf-8') as f:
        verify = f.read()
    vparts = verify.split('---')
    has_version = 'version:' in vparts[1] if len(vparts) > 1 else False
    print(f'OK: {os.path.basename(fpath)} version_in_fm={has_version}')
