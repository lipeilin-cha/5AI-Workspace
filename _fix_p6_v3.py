# -*- coding: utf-8 -*-
import os

fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    raw = f.read()

# Decode
for enc in ['utf-8-sig', 'utf-8']:
    try:
        content = raw.decode(enc)
        print(f'Decoded with {enc}')
        break
    except:
        continue

# Fix P.6 line: change _governance to _governance\WinClawAI_白皮书
old_str = '"_governance" -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "卷" }'
new_str = '"_governance\\WinClawAI_白皮书" -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "卷" }'

if old_str in content:
    content = content.replace(old_str, new_str)
    print('P.6: Directory path fixed')
else:
    print('P.6: Pattern not found, searching...')
    for i, line in enumerate(content.split('\n')):
        if '卷' in line and '_governance' in line:
            print(f'  Line {i+1}: {line}')

# Write back with UTF-8 BOM
with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))

print('Done')
