# -*- coding: utf-8 -*-
import re

fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

# Determine encoding
with open(fpath, 'rb') as f:
    raw = f.read(4)

if raw[:3] == b'\xef\xbb\xbf':
    enc = 'utf-8-sig'
    print('File has UTF-8 BOM')
else:
    enc = 'utf-8'
    print('File has no BOM')

with open(fpath, 'r', encoding=enc) as f:
    content = f.read()

# Fix: change directory path from _governance to _governance\WinClawAI_白皮书
# Only for the P.6 line that searches for 白皮书 files
lines = content.split('\n')
found = False
for i, line in enumerate(lines):
    if '_governance' in line and '卷' in line and 'Get-ChildItem' in line:
        old_line = line
        # Replace the directory path
        new_line = line.replace(
            '"_governance"',
            '"_governance\\WinClawAI_白皮书"'
        )
        lines[i] = new_line
        found = True
        print(f'Line {i+1} fixed:')
        print(f'  OLD: {old_line.strip()}')
        print(f'  NEW: {new_line.strip()}')
        break

if not found:
    print('Line not found')

content = '\n'.join(lines)

with open(fpath, 'w', encoding='utf-8-sig') as f:
    f.write(content)

print('Done - P.6 path fixed')
