import os

hook_path = 'tools/pre-commit-hook.ps1'

with open(hook_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Define the new checks
adm_check = r'''

# --- ADM 三字段强制检查 (P0-7.1) ---
Write-Host "[Hook] 检查 ADM 三字段..."
$adrFiles = Get-ChildItem "_governance/ADR" -Filter "*.md" -File | Where-Object { $_.Name -ne "_ADR_TEMPLATE.md" }
foreach ($f in $adrFiles) {
    $fc = Get-Content $f.FullName -Raw -Encoding UTF8
    $errors = @()
    if ($fc -notmatch '(?m)^\s*decision\s*:') { $errors += "缺失 'decision'" }
    if ($fc -notmatch '(?m)^\s*alternatives\s*:') { $errors += "缺失 'alternatives'" }
    if ($fc -notmatch '(?m)^\s*consequences\s*:') { $errors += "缺失 'consequences'" }
    if ($errors.Count -gt 0) {
        Write-Host " [FAIL] ADR $($f.Name) 不合规: $($errors -join ', ')" -ForegroundColor Red
        exit 1
    }
}
Write-Host " [PASS] ADM 三字段检查通过" -ForegroundColor Green

# --- 文件名白名单检查 (P0-1.2) ---
Write-Host "[Hook] 检查文件名规范..."
# Reject files with uppercase (except README), spaces, or emoji
$stagedFiles = git diff --cached --name-only --diff-filter=ACM | Where-Object { $_ -match '\.md$' }
foreach ($file in $stagedFiles) {
    $basename = Split-Path $file -Leaf
    if ($basename -ne "README.md" -and $basename -cmatch '[A-Z\s]') {
        Write-Host " [FAIL] 文件名 '$basename' 含有大写字母或空格" -ForegroundColor Red
        exit 1
    }
}
Write-Host " [PASS] 文件名规范检查通过" -ForegroundColor Green

'''

# Find injection point - after placeholder WARN section, before output
marker = '# type:placeholder => WARN'
idx = content.rfind(marker)
if idx > 0:
    # Find next # after this marker
    next_section = content.find('\n#', idx)
    if next_section > 0:
        new_content = content[:next_section] + adm_check + content[next_section:]
    else:
        # Append at end
        new_content = content + adm_check
else:
    # Append at end
    new_content = content + adm_check

with open(hook_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Hook enhanced: ADM check + Filename check injected')

# Verify
with open(hook_path, 'r', encoding='utf-8') as f:
    result = f.read()
print(f'ADM check present: {"ADM 三字段" in result}')
print(f'Filename check present: {"文件名白名单" in result or "文件名规范" in result}')
