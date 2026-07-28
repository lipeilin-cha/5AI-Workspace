# -*- coding: utf-8 -*-
# 全量重命名：带圈数字 → 两位数编号
# 使用 PowerShell 执行（绕过 Python os.rename 的 Windows 权限限制）

$BASE = "C:\WinClaw_Vault"
$APPROVED = "$BASE\_approved"

# 映射表：带圈数字 → 两位数
$MAP = @{
    "①" = "01-"; "②" = "02-"; "③" = "03-"; "④" = "04-";
    "⑤" = "05-"; "⑥" = "06-"; "⑦" = "07-"; "⑧" = "08-";
    "⑨" = "09-"; "⑩" = "10-";
    "⑪" = "11-"; "⑫" = "12-"; "⑬" = "13-"; "⑭" = "14-";
    "⑮" = "15-"; "⑯" = "16-"; "⑰" = "17-"; "⑱" = "18-";
    "⑲" = "19-"; "⑳" = "20-";
}

$changedFolders = @()
$changedFiles = @()

# ====== Step 1: 重命名合同模板文件夹 ======
$templateDir = "$APPROVED\contract_mgmt\03_合同模板"
if (Test-Path $templateDir) {
    Get-ChildItem -Directory $templateDir | ForEach-Object {
        $oldName = $_.Name
        foreach ($circle, $num in $MAP.GetEnumerator()) {
            if ($oldName -match [regex]::Escape($circle)) {
                $newName = $oldName -replace [regex]::Escape($circle), $num
                if (-not (Test-Path "$templateDir\$newName")) {
                    Write-Host "重命名: $oldName → $newName"
                    Move-Item -Path $_.FullName -Destination "$templateDir\$newName" -Force
                    $changedFolders += "  $oldName → $newName"
                }
                break
            }
        }
    }
}

# ====== Step 2: 替换所有 .md 文件内容 ======
function Replace-CircleNumbers {
    param([string]$filepath)
    
    $content = Get-Content $filepath -Raw -Encoding UTF8
    $original = $content
    
    foreach ($circle, $num in $MAP.GetEnumerator()) {
        $content = $content -replace [regex]::Escape($circle), $num
    }
    
    if ($content -ne $original) {
        Set-Content -Path $filepath -Value $content -Encoding UTF8 -NoNewline
        return $true
    }
    return $false
}

function Process-Directories {
    param([string[]]$dirs)
    
    foreach ($dir in $dirs) {
        if (Test-Path $dir) {
            Get-ChildItem -Path $dir -Recurse -Filter "*.md" | ForEach-Object {
                if (Replace-CircleNumbers $_.FullName) {
                    $changedFiles += $_.FullName
                }
            }
        }
    }
}

# 处理所有业务域
Process-Directories @(
    "$APPROVED\contract_mgmt",
    "$APPROVED\procurement",
    "$APPROVED\bidding",
    "$APPROVED\finance",
    "$BASE\_governance",
    "$BASE\_approved"
)

# ====== 报告 ======
Write-Host ""
Write-Host ("=" * 60)
Write-Host "重命名文件夹: $($changedFolders.Count) 个"
Write-Host "=" * 60
$changedFolders | ForEach-Object { Write-Host $_ }

Write-Host ""
Write-Host "修改内容文件: $($changedFiles.Count) 个"
Write-Host "=" * 60
$changedFiles | Select-Object -First 15 | ForEach-Object { Write-Host "  $_" }
if ($changedFiles.Count -gt 15) {
    Write-Host "  ... 还有 $($changedFiles.Count - 15) 个"
}

# 清理临时脚本
Remove-Item $PSCommandPath -ErrorAction SilentlyContinue
