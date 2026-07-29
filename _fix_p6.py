fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'
with open(fpath, 'r', encoding='utf-8-sig') as f:
    content = f.read()

old = 'Get-ChildItem "$root\_governance" -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "卷" }'
new = 'Get-ChildItem "$root\_governance\WinClawAI_白皮书" -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "卷" }'

if old in content:
    content = content.replace(old, new)
    with open(fpath, 'w', encoding='utf-8-sig') as f:
        f.write(content)
    print('P.6 path fixed')
else:
    print('Pattern not found - checking content...')
    # debug: find the line
    for i, line in enumerate(content.split('\n')):
        if '_governance' in line and '卷' in line:
            print(f'  Line {i+1}: {line.strip()}')
