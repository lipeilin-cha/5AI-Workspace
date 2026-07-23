<#
.SYNOPSIS
  按 checklist 勾选结果精确迁移文件
.DESCRIPTION
  读取 migration_checklist.md 中的 [x] 勾选状态，
  只迁移被勾选的文件，未勾选的跳过。
#>

$ErrorActionPreference = "Stop"
$startTime = Get-Date

$ScriptDir     = $PSScriptRoot
$ChecklistPath = Join-Path $ScriptDir "migration_checklist.md"
$SummaryPath   = Join-Path $ScriptDir "migration_summary.json"
$VaultRoot     = "C:\WinClaw_Vault"
$DestStaging   = Join-Path $VaultRoot "00_core_brain\_staging"
$GraveyardPath = Join-Path $VaultRoot "00_core_brain\_archive\L0_graveyard"
$SourceBase1   = "D:\5AI-Workspace\00_大脑_Obsidian\_approved"
$SourceBase2   = "D:\5AI-Workspace\00_大脑_Obsidian\_staging"
$MappingFile   = Join-Path $ScriptDir "path_mapping.json"
$LogPath       = Join-Path $VaultRoot "00_core_brain\_metrics\migration.log"

# 确保目录
@($DestStaging, $GraveyardPath, (Split-Path $LogPath -Parent)) | ForEach-Object {
    if (-not (Test-Path $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
}

# 加载映射
$mapping = Get-Content $MappingFile -Raw | ConvertFrom-Json

# 读取 checklist
if (-not (Test-Path $ChecklistPath)) {
    Write-Host "❌ 找不到清单文件: $ChecklistPath" -ForegroundColor Red
    Write-Host "   请先运行 export_checklist.ps1 生成清单" -ForegroundColor Yellow
    exit 1
}

$checklistContent = Get-Content $ChecklistPath -Encoding UTF8

# 解析勾选状态
# 格式: - [x] 文件名   或   - [ ] 文件名
$checkedFiles   = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
$uncheckedFiles = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)

foreach ($line in $checklistContent) {
    if ($line -match '^\s*-\s*\[([ xX])\]\s*(.+)$') {
        $isChecked = $matches[1].Trim() -eq 'x' -or $matches[1].Trim() -eq 'X'
        $fileName  = $matches[2].Trim()
        if ($isChecked) {
            [void]$checkedFiles.Add($fileName)
        } else {
            [void]$uncheckedFiles.Add($fileName)
        }
    }
}

Write-Host "📋 勾选统计:" -ForegroundColor Cyan
Write-Host "   已勾选(迁移): $($checkedFiles.Count)" -ForegroundColor Green
Write-Host "   未勾选(跳过): $($uncheckedFiles.Count)" -ForegroundColor Yellow
Write-Host ""

# 确认
$confirm = Read-Host "确认开始迁移？只迁移已勾选的文件 (Y/N)"
if ($confirm -notmatch '^[Yy]$') {
    Write-Host "已取消" -ForegroundColor Yellow
    exit 0
}

# ===== 迁移逻辑 =====
$stats = [PSCustomObject]@{ Migrated = 0; Skipped = 0; Errors = 0 }

# 确定目标子目录
function Get-TargetSubdir {
    param([string]$RelativePath)
    foreach ($key in $mapping.PSObject.Properties.Name) {
        if ($RelativePath -match [Regex]::Escape($key)) {
            return $mapping.$key
        }
    }
    return $null
}

# 补全 M1 头
function Add-M1Header {
    param([string]$FilePath, [string]$Domain)
    $head = Get-Content $FilePath -TotalCount 5 -ErrorAction SilentlyContinue
    if ($head -match '^---') { return }
    $today = (Get-Date).ToString('yyyy-MM-dd')
    $m1 = @"
---
trust_level: L1
source: 外部导入
owner: lipeilin
tags: [$Domain]
review_date: $((Get-Date).AddMonths(6).ToString('yyyy-MM-dd'))
migration_date: $today
---

"@
    $content = Get-Content $FilePath -Raw -Encoding UTF8
    Set-Content $FilePath -Value ($m1 + $content) -Encoding UTF8
}

# 遍历源文件，只迁移勾选的
$sources = @()
if (Test-Path $SourceBase1) { $sources += $SourceBase1 }
if (Test-Path $SourceBase2) { $sources += $SourceBase2 }

foreach ($src in $sources) {
    Get-ChildItem -Path $src -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
        $file = $_
        $fileName = $file.Name

        # 检查是否被勾选
        if (-not $checkedFiles.Contains($fileName)) {
            # 未勾选，跳过
            $stats.Skipped++
            return
        }

        # 确定目标路径
        $relPath = $file.FullName.Substring($src.Length + 1)
        $targetDir = Get-TargetSubdir -RelativePath $relPath

        if ([string]::IsNullOrEmpty($targetDir)) {
            $destDir = $DestStaging  # 未映射的放根目录
            $domain = "unknown"
        } else {
            $destDir = Join-Path $DestStaging $targetDir
            $domain = $targetDir
        }

        if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }

        $destFile = Join-Path $destDir $fileName
        if (Test-Path $destFile) {
            $counter = 1
            while (Test-Path $destFile) {
                $destFile = Join-Path $destDir "$($file.BaseName)_v$counter$($file.Extension)"
                $counter++
            }
        }

        try {
            Copy-Item -Path $file.FullName -Destination $destFile -Force
            if ($file.Extension -eq '.md') { Add-M1Header -FilePath $destFile -Domain $domain }
            $stats.Migrated++
            Write-Host "  ✅ $fileName -> $domain\" -ForegroundColor Green
            "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | MIGRATED | $($file.FullName) -> $destFile" | Out-File -FilePath $LogPath -Append -Encoding UTF8
        } catch {
            $stats.Errors++
            Write-Host "  ❌ $fileName - $_" -ForegroundColor Red
        }
    }
}

# 处理被勾选的"已拦截"文件（强制迁移）
# 这些在 checklist 里是 "🚫 已拦截" 区域中被勾选的
# 它们不在 checkedFiles 对应的源目录扫描中（因为被脚本拦截了），需要单独处理
# 由于拦截文件已被 Dry Run 识别，这里从 summary 读取
if (Test-Path $SummaryPath) {
    $summary = Get-Content $SummaryPath -Raw | ConvertFrom-Json
    foreach ($line in $summary.BlockedLines) {
        if ($line -match '->\s*(\S+)$') {
            $fileName = $matches[1]
            if ($checkedFiles.Contains($fileName)) {
                # 用户在拦截区勾选了它，强制迁移
                $fullPath = $line -replace '^.*🚫\s+\[BLOCK\]\s*','' -replace '\s*->.*$',''
                $fullPath = Join-Path $SourceBase1 $fullPath
                if (Test-Path $fullPath) {
                    $destFile = Join-Path $DestStaging $fileName
                    Copy-Item -Path $fullPath -Destination $destFile -Force
                    Add-M1Header -FilePath $destFile -Domain "salvaged"
                    $stats.Migrated++
                    Write-Host "  🔓 [强制迁移] $fileName" -ForegroundColor Cyan
                }
            }
        }
    }
}

# 摘要
$duration = (Get-Date) - $startTime
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "✅ 精确迁移完成！" -ForegroundColor Green
Write-Host "-----------------------------------------"
Write-Host "成功迁移: $($stats.Migrated)" -ForegroundColor Green
Write-Host "跳过(未勾选): $($stats.Skipped)" -ForegroundColor Yellow
Write-Host "错误: $($stats.Errors)" -ForegroundColor Red
Write-Host "执行耗时: $($duration.TotalSeconds) 秒"
Write-Host "=========================================" -ForegroundColor Cyan

"$(Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | CHECKLIST_MIGRATION | Migrated: $($stats.Migrated) | Skipped: $($stats.Skipped) | Errors: $($stats.Errors)" | Out-File -FilePath $LogPath -Append -Encoding UTF8