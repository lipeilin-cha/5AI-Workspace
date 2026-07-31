import re

path = r'C:\WinClaw_Vault\tools\pre-commit-checks.ps1'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Grace period message with $graceDays followed by Chinese + :
content = content.replace(
    'Write-Host "  \u2139\ufe0f [INFO] \u6587\u4ef6\u4ecd\u5728\u5bbd\u9650\u671f\u5185 ($($age.Days)/$graceDays \u5929): $relativePath"',
    'Write-Host ("  \u2139\ufe0f [INFO] \u6587\u4ef6\u4ecd\u5728\u5bbd\u9650\u671f\u5185 (" + $age.Days + "/" + $graceDays + " \u5929): " + $relativePath)'
)

# Fix 2: $graceDays followed by more Chinese
content = content.replace(
    'Write-Host "  \u274c [FAIL] \u00a72.1.3-6: \u6587\u4ef6\u8d85\u8fc7 $graceDays \u5929\u5bbd\u9650\u671f\uff0c\u5fc5\u987b\u5408\u89c4: $relativePath"',
    'Write-Host ("  \u274c [FAIL] \u00a72.1.3-6: \u6587\u4ef6\u8d85\u8fc7 " + $graceDays + " \u5929\u5bbd\u9650\u671f\uff0c\u5fc5\u987b\u5408\u89c4: " + $relativePath)'
)

# Fix 3-7: ${file}:中文 -> $file + ':中文'
content = content.replace(
    '+= ("${file}: \u5bbd\u9650\u671f\u8fc7\u671f")',
    '+= ($file + ": \u5bbd\u9650\u671f\u8fc7\u671f")'
)
content = content.replace(
    '+= ("${file}: \u547d\u540d\u4e0d\u89c4\u8303")',
    '+= ($file + ": \u547d\u540d\u4e0d\u89c4\u8303")'
)
content = content.replace(
    '+= ("${file}: Frontmatter \u4e0d\u5b8c\u6574")',
    '+= ($file + ": Frontmatter \u4e0d\u5b8c\u6574")'
)
content = content.replace(
    '+= ("${file}: YAML \u8bed\u6cd5\u9519\u8bef")',
    '+= ($file + ": YAML \u8bed\u6cd5\u9519\u8bef")'
)
content = content.replace(
    '+= ("${file}: Trust Level \u975e\u6cd5")',
    '+= ($file + ": Trust Level \u975e\u6cd5")'
)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print('All fixes applied successfully')
