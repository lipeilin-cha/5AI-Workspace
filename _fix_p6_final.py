# -*- coding: utf-8 -*-
import re

fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    content = f.read().decode('utf-8-sig')

lines = content.split('\n')
line = lines[100]

print('Line 101 content (repr):')
print(repr(line))
print()

# Find the exact position of _governance
idx = line.find('_governance')
if idx >= 0:
    # Show context for diagnosis
    ctx_before = max(0, idx-20)
    ctx_after = min(len(line), idx+40)
    print(f'Context: {repr(line[ctx_before:ctx_after])}')
    print(f'Chars around _governance: {[c for c in line[idx-1:idx+12]]}')
    
    # The issue - in PowerShell, the backslash is a literal character
    # So $root\_governance has \ before _governance
    
    # Replace with proper path
    # Strategy: split the path part and reconstruct
    old_part = '"$root\\_governance"'
    new_part = '"$root\\_governance\\WinClawAI_白皮书"'
    
    if old_part in line:
        lines[100] = line.replace(old_part, new_part)
        print('Replacement successful!')
        print(f'New line: {repr(lines[100])}')
    else:
        print(f'Cannot find {repr(old_part)} in line')
        print(f'Line ends with: {repr(line[-50:])}')
else:
    print('_governance not found in line 101')

content = '\n'.join(lines)

with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))

print('\nDone')
