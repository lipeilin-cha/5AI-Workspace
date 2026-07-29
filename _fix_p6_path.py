fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'
with open(fpath, 'r', encoding='utf-8-sig') as f:
    lines = f.readlines()

found = False
for i, line in enumerate(lines):
    if '_governance' in line and 'WinClawAI' not in line and '卷' in line and 'Get-ChildItem' in line:
        lines[i] = line.replace(
            '"_governance"',
            '"_governance\\WinClawAI_白皮书"'
        )
        found = True
        print(f'Fixed line {i+1}')
        break

if found:
    with open(fpath, 'w', encoding='utf-8-sig') as f:
        f.writelines(lines)
    print('Done - directory path fixed')
else:
    print('Line not found - maybe already fixed')
