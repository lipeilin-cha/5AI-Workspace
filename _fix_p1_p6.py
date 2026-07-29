import re

fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'
with open(fpath, 'r', encoding='utf-8-sig') as f:
    content = f.read()

changes = 0

# 替换1：宪法文件路径（去emoji）
old1 = '\U0001f4dc 宪法修正案：WinClaw\u6cbb\u7406\u7f8e\u5b66\u4e09\u539f\u5219.md'
content = content.replace('\U0001f4dc 宪法修正案：WinClaw治理美学三原则.md', '宪法修正案：WinClaw治理美学三原则.md')
changes += 1
print('Replaced 1: 宪法文件路径去emoji')

# 替换2：白皮书搜索路径（指向子目录）
# Find the exact line matching the pattern
lines = content.split('\n')
for i, line in enumerate(lines):
    if '_governance' in line and '白皮书' in line and 'Get-ChildItem' in line and 'Filter' in line:
        old_line = line
        # Replace the path inside Get-ChildItem
        new_line = line.replace(
            'Get-ChildItem "C:\\WinClaw_Vault\\_governance"',
            'Get-ChildItem "C:\\WinClaw_Vault\\_governance\\WinClawAI_白皮书"'
        )
        # Replace the Name -match pattern
        new_line = new_line.replace(
            '$_.Name -match "白皮书"',
            '$_.Name -match "卷"'
        )
        lines[i] = new_line
        changes += 1
        print(f'Replaced line {i+1}: 白皮书搜索路径')
        print(f'  OLD: {old_line.strip()}')
        print(f'  NEW: {new_line.strip()}')
        break

content = '\n'.join(lines)

# 替换3：中枢MOC的宪法链接检查（去emoji）
content = content.replace(
    '\U0001f4dc 宪法修正案：WinClaw治理美学三原则',
    '宪法修正案：WinClaw治理美学三原则'
)
changes += 1
print('Replaced 3: 中枢MOC宪法链接检查去emoji')

with open(fpath, 'w', encoding='utf-8-sig') as f:
    f.write(content)

print(f'\nTotal: {changes} replacements made')
print('Done')
