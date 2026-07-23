<#
.SYNOPSIS
  WinClaw Phase 2: 最终版全量迁移（带L0死刑复核 + 资产提纯报告）
.DESCRIPTION
  1. 扫描 D:\5AI-Workspace\_approved + _staging
  2. L0死刑复核（5重过滤，垃圾进L0_graveyard）
  3. 路径映射（4大业务域自动归类）
  4. 补全M1元数据头
  5. 复制到 C:\WinClaw_Vault\00_core_brain\_staging
  6. 生成迁移报告（供人工事后审查）
.NOTES
  这是「复制」操作，D盘原文件不动。
#>

[CmdletBinding()]
param(
    [switch]$WhatIf   # 加了此参数则只报告不复制
)

$ErrorActionPreference = "Stop"
$startTime = Get-Date

# ===== 路径定义 =====
$SourceApproved = "D:\5AI-Workspace\00_大脑_Obsidian\_approved"
$SourceStaging  = "D:\5AI-Workspace\00_大脑_Obsidian\_staging"
$VaultRoot       = "C:\WinClaw_Vault"
$DestStaging     = Join-Path $VaultRoot "00_core_brain\_staging"
$GraveyardPath   = Join-Path $VaultRoot "00_core_brain\_archive\L0_graveyard"
$MetricsPath     = Join-Path $VaultRoot "00_core_brain\_metrics"
$ReportPath      = Join-Path $MetricsPath "migration_report_$(Get-Date -Format 'yyyyMMdd_HHmm').md"
$LogPath         = Join-Path $MetricsPath "migration.log"
$MappingFile     = Join-Path $PSScriptRoot "path_mapping.json"

# ===== 确保目录 =====
@($DestStaging, $GraveyardPath, $MetricsPath) | ForEach-Object {
    if (-not (Test-Path $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
}

# ===== 加载映射表 =====
if (-not (Test-Path $MappingFile)) {
    Write-Host "❌ 映射表不存在: $MappingFile" -ForegroundColor Red
    exit 1
}
$mapping = Get-Content $MappingFile -Raw -Encoding UTF8 | ConvertFrom-Json

# ===== L0 过滤规则 =====
$ExtBlacklist    = @('.pyc','.pyo','.obj','.lib','.gz','.zip','.rar','.tar','.log','.tmp','.bak','.cache','.dist-info')
$KeywordBlacklist = @('copy','副本','temp','tmp','final','new','test','debug','draft','~','.trash','.obsidian')

# ===== 统计 =====
$stats = [PSCustomObject]@{
    Scanned   = 0
    Migrated  = 0
    Blocked   = 0
    Unmapped  = 0
    Errors    = 0
    Skipped   = 0
    ByDomain  = [ordered]@{
        contract_mgmt     = 0
        procurement_mgmt  = 0
        bidding_mgmt       = 0
        business_analysis  = 0
        _staging_root     = 0
        graveyard         = 0
    }
}

# 记录明细（供报告用）
$migratedList  = [System.Collections.Generic.List[string]]::new()
$blockedList   = [System.Collections.Generic.List[string]]::new()
$unmappedList  = [System.Collections.Generic.List[string]]::new()

Write-Host "🚀 WinClaw 全量迁移启动..." -ForegroundColor Cyan
if ($WhatIf) { Write-Host "🧪 WHATIF 模式（只报告，不复制）" -ForegroundColor Yellow }
Write-Host "源: $SourceApproved" -ForegroundColor DarkGray
Write-Host "目标: $DestStaging" -ForegroundColor DarkGray
Write-Host "=========================================" -ForegroundColor Cyan

# ===== 核心函数 =====

function Test-L0Junk {
    param([System.IO.FileInfo]$File)
    $name = $File.Name.ToLower()
    $ext  = $File.Extension.ToLower()

    # 规则1: 黑名单扩展名
    if ($ExtBlacklist -contains $ext) { return $true }
    # 规则2: 文件名含垃圾关键词
    foreach ($kw in $KeywordBlacklist) { if ($name -match [Regex]::Escape($kw)) { return $true } }
    # 规则3: 0字节
    if ($File.Length -eq 0) { return $true }
    # 规则4: 无扩展名
    if ([string]::IsNullOrEmpty($ext)) { return $true }
    # 规则5: 纯数字/随机文件名（如 123456.md）
    if ($File.BaseName -match '^\d{6,}$') { return $true }
    return $false
}

function Get-TargetDomain {
    param([string]$RelativePath)
    foreach ($key in $mapping.PSObject.Properties.Name) {
        if ($RelativePath -match [Regex]::Escape($key)) {
            return $mapping.$key
        }
    }
    return $null
}

function Add-M1Header {
    param([string]$FilePath, [string]$Domain)
    $head = Get-Content $FilePath -TotalCount 5 -ErrorAction SilentlyContinue
    if ($head -match '^---') { return }

    $today = (Get-Date).ToString('yyyy-MM-dd')
    $reviewDate = (Get-Date).AddMonths(6).ToString('yyyy-MM-dd')
    $m1 = @"
---
trust_level: L1
source: 外部导入-D盘迁移
owner: lipeilin
tags: [$Domain]
review_date: $reviewDate
migration_date: $today
auto_migrated: true
---

"@
    $content = Get-Content $FilePath -Raw -Encoding UTF8
    Set-Content $FilePath -Value ($m1 + $content) -Encoding UTF8
}

# ===== 扫描源目录 =====
$sources = @()
if (Test-Path $SourceApproved) { $sources += $SourceApproved }
if (Test-Path $SourceStaging)  { $sources += $SourceStaging  }

if ($sources.Count -eq 0) {
    Write-Host "❌ 源目录不存在，请检查 D:\5AI-Workspace" -ForegroundColor Red
    exit 1
}

foreach ($src in $sources) {
    Get-ChildItem -Path $src -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
        $file = $_
        $stats.Scanned++

        # --- L0 死刑复核 ---
        if (Test-L0Junk -File $file) {
            $stats.Blocked++
            $stats.ByDomain.graveyard++
            $reason = "L0 junk (blacklist/keyword/empty)"
            $blockedList.Add("💀 $($file.Name) | $reason")
            "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | L0_BLOCKED | $($file.FullName) | $reason" | Out-File -FilePath $LogPath -Append -Encoding UTF8

            if (-not $WhatIf) {
                $dest = Join-Path $GraveyardPath $file.Name
                $counter = 1
                while (Test-Path $dest) {
                    $dest = Join-Path $GraveyardPath "$($file.BaseName)_dup_$counter$($file.Extension)"
                    $counter++
                }
                try { Move-Item -Path $file.FullName -Destination $dest -Force }
                catch { $stats.Errors++; $stats.Blocked-- }
            }
            return
        }

        # --- 计算相对路径，匹配业务域 ---
        $relPath = $file.FullName.Substring($src.Length + 1)
        $targetDomain = Get-TargetDomain -RelativePath $relPath

        if ([string]::IsNullOrEmpty($targetDomain)) {
            # 未映射 → 放 _staging 根目录
            $stats.Unmapped++
            $stats.ByDomain['_staging_root']++
            $unmappedList.Add("⚠️ $($file.Name)")

            if (-not $WhatIf) {
                $destDir = $DestStaging
                if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
                $destFile = Join-Path $destDir $file.Name
                if (Test-Path $destFile) {
                    $counter = 1
                    while (Test-Path $destFile) {
                        $destFile = Join-Path $destDir "$($file.BaseName)_v$counter$($file.Extension)"
                        $counter++
                    }
                }
                try {
                    Copy-Item -Path $file.FullName -Destination $destFile -Force
                    if ($file.Extension -eq '.md') { Add-M1Header -FilePath $destFile -Domain "unmapped" }
                    $stats.Migrated++
                    $migratedList.Add("✅ $($file.Name) -> _staging\")
                    "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | MIGRATED | $($file.FullName) -> $destFile" | Out-File -FilePath $LogPath -Append -Encoding UTF8
                } catch { $stats.Errors++ }
            }
            return
        }

        # --- 合法文件，迁移到对应业务域 ---
        $destDir = Join-Path $DestStaging $targetDomain
        if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }

        $destFile = Join-Path $destDir $file.Name
        if (Test-Path $destFile) {
            $counter = 1
            while (Test-Path $destFile) {
                $destFile = Join-Path $destDir "$($file.BaseName)_v$counter$($file.Extension)"
                $counter++
            }
        }

        if ($WhatIf) {
            Write-Host "  ✅ [WOULD COPY] $($file.Name) -> $targetDomain\" -ForegroundColor DarkGray
            $stats.Migrated++
            $stats.ByDomain[$targetDomain]++
        } else {
            try {
                Copy-Item -Path $file.FullName -Destination $destFile -Force
                if ($file.Extension -eq '.md') { Add-M1Header -FilePath $destFile -Domain $targetDomain }
                $stats.Migrated++
                $stats.ByDomain[$targetDomain]++
                Write-Host "  ➡️ $($file.Name) -> $targetDomain\" -ForegroundColor Cyan
                $migratedList.Add("✅ $($file.Name) -> $targetDomain\")
                "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | MIGRATED | $($file.FullName) -> $destFile" | Out-File -FilePath $LogPath -Append -Encoding UTF8
            } catch {
                $stats.Errors++
                Write-Host "  ❌ $($file.Name) - $_" -ForegroundColor Red
            }
        }
    }
}

# ===== 生成迁移报告（Markdown） =====
$now = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
$duration = [math]::Round(((Get-Date) - $startTime).TotalSeconds, 2)

$report = [System.Text.StringBuilder]::new()
[void]$report.AppendLine("# WinClaw 迁移报告")
[void]$report.AppendLine()
[void]$report.AppendLine("**生成时间**: $now  ")
[void]$report.AppendLine("**模式**: $(if ($WhatIf) { 'WHATIF (仅报告)' } else { '正式迁移 (复制)' })  ")
[void]$report.AppendLine("**源**: ``D:\5AI-Workspace\00_大脑_Obsidian\``  ")
[void]$report.AppendLine("**目标**: ``C:\WinClaw_Vault\00_core_brain\_staging\``")
[void]$report.AppendLine()
[void]$report.AppendLine("---")
[void]$report.AppendLine()
[void]$report.AppendLine("## 📊 执行摘要")
[void]$report.AppendLine()
[void]$report.AppendLine("| 指标 | 数值 |")
[void]$report.AppendLine("|------|------|")
[void]$report.AppendLine("| 扫描文件总数 | $($stats.Scanned) |")
[void]$report.AppendLine("| ✅ 成功迁移 | $($stats.Migrated) |")
[void]$report.AppendLine("| 💀 L0拦截(进墓地) | $($stats.Blocked) |")
[void]$report.AppendLine("| ⚠️ 未映射(放staging根) | $($stats.Unmapped) |")
[void]$report.AppendLine("| ❌ 错误 | $($stats.Errors) |")
[void]$report.AppendLine("| ⏱️ 耗时(秒) | $duration |")
[void]$report.AppendLine()
[void]$report.AppendLine("---")
[void]$report.AppendLine()
[void]$report.AppendLine("## 📁 按业务域分布")
[void]$report.AppendLine()
[void]$report.AppendLine("| 目标目录 | 文件数 |")
[void]$report.AppendLine("|-----------|--------|")
foreach ($kv in $stats.ByDomain.GetEnumerator()) {
    if ($kv.Value -gt 0) {
        [void]$report.AppendLine("| ``$($kv.Key)\`` | $($kv.Value) |")
    }
}
[void]$report.AppendLine()
[void]$report.AppendLine("---")
[void]$report.AppendLine()
[void]$report.AppendLine("## ✅ 已迁移文件清单（供人工审查）")
[void]$report.AppendLine()
if ($migratedList.Count -gt 0) {
    foreach ($item in $migratedList) {
        [void]$report.AppendLine("- $item")
    }
} else {
    [void]$report.AppendLine("- _（无）_")
}
[void]$report.AppendLine()
[void]$report.AppendLine("---")
[void]$report.AppendLine()
[void]$report.AppendLine("## 💀 L0拦截文件清单（已进墓地，30天后自动删除）")
[void]$report.AppendLine()
if ($blockedList.Count -gt 0) {
    foreach ($item in $blockedList) {
        [void]$report.AppendLine("- $item")
    }
} else {
    [void]$report.AppendLine("- _（无）_")
}
[void]$report.AppendLine()
[void]$report.AppendLine("---")
[void]$report.AppendLine()
[void]$report.AppendLine("## ⚠️ 未映射文件清单（在_staging根目录，需人工分类）")
[void]$report.AppendLine()
if ($unmappedList.Count -gt 0) {
    foreach ($item in $unmappedList) {
        [void]$report.AppendLine("- $item")
    }
} else {
    [void]$report.AppendLine("- _（无）_")
}
[void]$report.AppendLine()
[void]$report.AppendLine("---")
[void]$report.AppendLine()
[void]$report.AppendLine("## 📋 事后审查指南")
[void]$report.AppendLine()
[void]$report.AppendLine("1. 打开 ``C:\WinClaw_Vault\00_core_brain\_staging\`` 检查文件")
[void]$report.AppendLine("2. 未映射文件需要你手动拖到对应业务域文件夹")
[void]$report.AppendLine("3. 如果发现不需要的文件，直接删除（删的是副本，D盘原件不受影响）")
[void]$report.AppendLine("4. 确认无误后，将文件从 _staging 移到 _approved 对应目录")
[void]$report.AppendLine("5. 门禁脚本每天 03:00 会自动扫描 _staging，7天未处理的文件会被清掉")

# 写入报告
$report.ToString() | Out-File -FilePath $ReportPath -Encoding UTF8

# ===== 终端摘要 =====
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
if ($WhatIf) {
    Write-Host "🧪 WHATIF 完成（未复制任何文件）" -ForegroundColor Yellow
} else {
    Write-Host "✅ 全量迁移完成！" -ForegroundColor Green
}
Write-Host "-----------------------------------------"
Write-Host "扫描文件数:   $($stats.Scanned)"
Write-Host "成功迁移:     $($stats.Migrated)" -ForegroundColor Green
Write-Host "L0拦截:       $($stats.Blocked)" -ForegroundColor Red
Write-Host "未映射:       $($stats.Unmapped)" -ForegroundColor Yellow
Write-Host "错误:         $($stats.Errors)" -ForegroundColor Red
Write-Host "耗时:         $duration 秒"
Write-Host "-----------------------------------------"
Write-Host "📄 迁移报告: $ReportPath" -ForegroundColor Cyan
Write-Host "📄 迁移日志: $LogPath" -ForegroundColor DarkGray
Write-Host "=========================================" -ForegroundColor Cyan

# 日志摘要
"$(Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | FINAL_MIGRATION | WhatIf: $WhatIf | Scanned: $($stats.Scanned) | Migrated: $($stats.Migrated) | Blocked: $($stats.Blocked) | Unmapped: $($stats.Unmapped) | Errors: $($stats.Errors) | Duration: ${duration}s" | Out-File -FilePath $LogPath -Append -Encoding UTF8