# -*- coding: utf-8 -*-
fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    raw = f.read()

# Now it should be UTF-8 BOM
content = raw.decode('utf-8-sig')
print(f'File loaded: {len(content)} chars, UTF-8 BOM')

lines = content.split('\n')
for i, line in enumerate(lines):
    if '_governance' in line and '卷' in line and 'Get-ChildItem' in line:
        print(f'Line {i+1}: {line}')
        # Replace the directory
        lines[i] = line.replace(
            '"_governance"',
            '"_governance\\WinClawAI_白皮书"'
        )
        print(f'Fixed -> {lines[i]}')
        break

content = '\n'.join(lines)

with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))

print('Done - P.6 path fixed')
