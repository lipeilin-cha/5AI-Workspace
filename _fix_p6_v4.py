# -*- coding: utf-8 -*-
fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    raw = f.read()

print(f'First 4 bytes: {[hex(x) for x in raw[:4]]}')

# Detect encoding
if raw[:2] == b'\xff\xfe':
    content = raw.decode('utf-16-le')
    print('Decoded as UTF-16 LE')
elif raw[:3] == b'\xef\xbb\xbf':
    content = raw.decode('utf-8-sig')
    print('Decoded as UTF-8 with BOM')
else:
    content = raw.decode('utf-8')
    print('Decoded as UTF-8')

# Fix P.6 line: change _governance to _governance\WinClawAI_白皮书
old_str = '"_governance" -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "卷" }'
new_str = '"_governance\\WinClawAI_白皮书" -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "卷" }'

if old_str in content:
    content = content.replace(old_str, new_str)
    print('P.6: Directory path fixed')
else:
    print('P.6: Pattern not found')
    for i, line in enumerate(content.split('\n')):
        if '卷' in line and '_governance' in line:
            print(f'  Line {i+1}: {repr(line[:120])}')

# Write back as UTF-8 with BOM
with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))

print(f'File size: {len(content)} chars, written as UTF-8 BOM')
print('Done')
