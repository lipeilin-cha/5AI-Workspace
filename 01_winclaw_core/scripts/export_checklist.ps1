<#
.SYNOPSIS
  导出 Dry Run 完整清单为可勾选的 Markdown 文件
.DESCRIPTION
  逐行解析 migrate_knowledge.ps1 -DryRun 的输出，
  生成一份带 [ ] 复选框的 Markdown 清单，方便人工筛选。
#>

$ErrorActionPreference = "Stop"

# 路径定义
$ScriptDir    = $PSScriptRoot
$MigrateScript = Join-Path $ScriptDir "migrate_knowledge.ps1"
$ChecklistPath = Join-Path $ScriptDir "migration_checklist.md"
$SummaryPath   = Join-Path $ScriptDir "migration_summary.json"

# 确保 migrate_knowledge.ps1 存在
if (-not (Test-Path $MigrateScript)) {
    Write-Host "❌ 找不到迁移脚本: $MigrateScript" -ForegroundColor Red
    exit 1
}

Write-Host "🚀 正在运行 Dry Run 并捕获输出..." -ForegroundColor Cyan

# 运行 Dry Run，捕获所有输出行
$dryRunOutput = & $MigrateScript -DryRun 2>&1 | ForEach-Object { $_.ToString() }

# 解析三类行
$migrateLines  = [System.Collections.Generic.List[string]]::new()
$blockedLines  = [System.Collections.Generic.List[string]]::new()
$unmappedLines = [System.Collections.Generic.List[string]]::new()

foreach ($line in $dryRunOutput) {
    if ($line -match '✅\s+\[MIGRATE\]') {
        $migrateLines.Add($line.Trim())
    }
    elseif ($line -match '🚫\s+\[BLOCK\]') {
        $blockedLines.Add($line.Trim())
    }
    elseif ($line -match '⚠️\s+\[UNMAPPED\]') {
        $unmappedLines.Add($line.Trim())
    }
}

# 统计
$totalMigrate  = $migrateLines.Count
$totalBlocked  = $blockedLines.Count
$totalUnmapped = $unmappedLines.Count

Write-Host "📊 Dry Run 统计:" -ForegroundColor Yellow
Write-Host "   待迁移: $totalMigrate" -ForegroundColor Green
Write-Host "   已拦截: $totalBlocked" -ForegroundColor Red
Write-Host "   未映射: $totalUnmapped" -ForegroundColor Yellow

# ===== 生成 Markdown 清单 =====
$now = (Get-Date).ToString('yyyy-MM-dd HH:mm')
$sb = [System.Text.StringBuilder]::new()

[void]$sb.AppendLine("# WinClaw 迁移筛选清单")
[void]$sb.AppendLine()
[void]$sb.AppendLine("> 生成时间: $now  ")
[void]$sb.AppendLine("> 操作方式: 把下面 `[ ]` 改成 `[x]` 表示**保留迁移**，保持 `[ ]` 表示**丢弃**  ")
[void]$sb.AppendLine("> 丢弃的文件不会迁移，也不会被删除（原文件留在 D 盘）")
[void]$sb.AppendLine()
[void]$sb.AppendLine("---")
[void]$sb.AppendLine()

# --- 第一部分：待迁移（默认全选）---
[void]$sb.AppendLine("## ✅ 待迁移文件（默认全部勾选，去掉勾选 = 不迁移）")
[void]$sb.AppendLine()
[void]$sb.AppendLine("**共 $totalMigrate 个文件**，按业务域分组：")
[void]$sb.AppendLine()

# 按目标域分组
$grouped = $migrateLines | ForEach-Object {
    # 提取文件名和目标域
    if ($_ -match '->\s*(\w+)\\') {
        [PSCustomObject]@{
            FullLine = $_
            Domain   = $matches[1]
            FileName = ($_ -split '\\\\')[-1] -replace ' -> .*$',''
        }
    }
} | Group-Object Domain

foreach ($grp in $grouped) {
    [void]$sb.AppendLine("### 📁 $($grp.Name) ($($grp.Count) 个)")
    [void]$sb.AppendLine()
    foreach ($item in $grp.Group) {
        # [x] = 默认勾选（保留）
        [void]$sb.AppendLine("- [x] $($item.FileName)")
    }
    [void]$sb.AppendLine()
}

# --- 第二部分：已拦截（默认全弃）---
[void]$sb.AppendLine("---")
[void]$sb.AppendLine()
[void]$sb.AppendLine("## 🚫 已拦截文件（默认全部不迁移，勾选 = 强制迁移）")
[void]$sb.AppendLine()
[void]$sb.AppendLine("**共 $totalBlocked 个文件**，这些是垃圾/临时文件，脚本会自动扔进 L0_graveyard：")
[void]$sb.AppendLine()

if ($totalBlocked -eq 0) {
    [void]$sb.AppendLine("- _（无）_")
} else {
    foreach ($line in $blockedLines) {
        $name = $line -replace '^.*🚫\s+\[BLOCK\]\s*','' -replace '\s*->.*$',''
        [void]$sb.AppendLine("- [ ] $name")
    }
}
[void]$sb.AppendLine()

# --- 第三部分：未映射（默认不勾选）---
[void]$sb.AppendLine("---")
[void]$sb.AppendLine()
[void]$sb.AppendLine("## ⚠️ 未映射文件（默认不迁移，勾选 = 迁移到 _staging 根目录）")
[void]$sb.AppendLine()
[void]$sb.AppendLine("**共 $totalUnmapped 个文件**，这些文件不在四大业务域映射表中：")
[void]$sb.AppendLine()

if ($totalUnmapped -eq 0) {
    [void]$sb.AppendLine("- _（无）_")
} else {
    foreach ($line in $unmappedLines) {
        $name = $line -replace '^.*⚠️\s+\[UNMAPPED\]\s*','' -replace '\s*\(.*$',''
        [void]$sb.AppendLine("- [ ] $name")
    }
}
[void]$sb.AppendLine()

# --- 操作说明 ---
[void]$sb.AppendLine("---")
[void]$sb.AppendLine()
[void]$sb.AppendLine("## 📋 操作说明")
[void]$sb.AppendLine()
[void]$sb.AppendLine("1. 用任意 Markdown 编辑器（如 Obsidian / VS Code / Typora）打开本文件")
[void]$sb.AppendLine("2. **保留迁移的**：确保是 `[x]`（已勾选）")
[void]$sb.AppendLine("3. **不要迁移的**：改成 `[ ]`（取消勾选）")
[void]$sb.AppendLine("4. 保存文件，然后运行：")
[void]$sb.AppendLine('   ```powershell')
[void]$sb.AppendLine('   & "C:\WinClaw_Vault\01_winclaw_core\scripts\migrate_from_checklist.ps1"')
[void]$sb.AppendLine('   ```')
[void]$sb.AppendLine("5. 脚本只会迁移你勾选了 `[x]` 的文件")

# 写入文件
$sb.ToString() | Out-File -FilePath $ChecklistPath -Encoding UTF8

# 同时保存 JSON 摘要（供迁移脚本读取）
$summary = [PSCustomObject]@{
    GeneratedAt    = $now
    MigrateCount   = $totalMigrate
    BlockedCount   = $totalBlocked
    UnmappedCount  = $totalUnmapped
    MigrateLines   = $migrateLines
    BlockedLines   = $blockedLines
    UnmappedLines  = $unmappedLines
}
$summary | ConvertTo-Json -Depth 3 | Out-File -FilePath $SummaryPath -Encoding UTF8

Write-Host ""
Write-Host "✅ 清单已生成: $ChecklistPath" -ForegroundColor Green
Write-Host "✅ 摘要已保存: $SummaryPath" -ForegroundColor Green
Write-Host ""
Write-Host "👉 请用 Markdown 编辑器打开 checklist，勾选要保留的文件，" -ForegroundColor Cyan
Write-Host "   然后运行 migrate_from_checklist.ps1 执行精确迁移。" -ForegroundColor Cyan