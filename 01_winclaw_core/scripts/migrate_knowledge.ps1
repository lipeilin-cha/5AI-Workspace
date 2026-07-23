<#
.SYNOPSIS
  WinClaw Phase 2: 旧盘知识迁移脚本 (Final Version)
.DESCRIPTION
  -DryRun 参数: 只统计不移动
  无参数: 正式迁移（过滤L0垃圾 + 路径映射 + M1补全）
#>

[CmdletBinding()]
param(
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$startTime = Get-Date

# ===== 路径定义 =====
$SourceApproved = "D:\5AI-Workspace\00_大脑_Obsidian\_approved"
$SourceStaging  = "D:\5AI-Workspace\00_大脑_Obsidian\_staging"
$VaultRoot       = "C:\WinClaw_Vault"
$DestStaging     = Join-Path $VaultRoot "00_core_brain\_staging"
$GraveyardPath   = Join-Path $VaultRoot "00_core_brain\_archive\L0_graveyard"
$MappingFile     = Join-Path $PSScriptRoot "path_mapping.json"
$LogPath         = Join-Path $VaultRoot "00_core_brain\_metrics\migration.log"

# ===== 确保目录存在 =====
@($DestStaging, $GraveyardPath, (Split-Path $LogPath -Parent)) | ForEach-Object {
    if (-not (Test-Path $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
}

# ===== 加载路径映射表 =====
if (-not (Test-Path $MappingFile)) {
    Write-Host "❌ 映射表不存在: $MappingFile" -ForegroundColor Red
    exit 1
}
$mapping = Get-Content $MappingFile -Raw | ConvertFrom-Json

# ===== 黑名单（直接拦截，不迁移）=====
$ExtBlacklist = @('.pyc','.pyo','.obj','.lib','.gz','.zip','.rar','.tar','.log','.tmp','.bak','.cache','.dist-info')
$KeywordBlacklist = @('copy','副本','temp','tmp','final','new','test','debug','draft','~')

# ===== 统计计数器 =====
$stats = [PSCustomObject]@{
    Scanned   = 0
    Migrated  = 0
    Blocked   = 0
    NoM1Header = 0
    Unmapped  = 0
    Errors    = 0
}

Write-Host "🚀 WinClaw 知识迁移程序启动..." -ForegroundColor Cyan
if ($DryRun) { Write-Host "🧪 DRY RUN 模式（只统计，不移动文件）" -ForegroundColor Yellow }
Write-Host "源(approved): $SourceApproved" -ForegroundColor DarkGray
Write-Host "源(staging):  $SourceStaging" -ForegroundColor DarkGray
Write-Host "目标:           $DestStaging" -ForegroundColor DarkGray
Write-Host "=========================================" -ForegroundColor Cyan

# ===== 核心迁移函数 =====
function Test-IsJunk {
    param([System.IO.FileInfo]$File)
    $name = $File.Name.ToLower()
    $ext  = $File.Extension.ToLower()

    # 规则1: 黑名单扩展名
    if ($ExtBlacklist -contains $ext) { return $true }
    # 规则2: 文件名含垃圾关键词
    foreach ($kw in $KeywordBlacklist) { if ($name -match $kw) { return $true } }
    # 规则3: 0字节文件
    if ($File.Length -eq 0) { return $true }
    # 规则4: 无扩展名
    if ([string]::IsNullOrEmpty($ext)) { return $true }
    return $false
}

function Get-TargetSubdir {
    param([string]$RelativePath)
    # 从相对路径中匹配业务域关键词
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
    if ($head -match '^---') { return } # 已有头，跳过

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

# ===== 扫描源目录 =====
$sources = @()
if (Test-Path $SourceApproved) { $sources += $SourceApproved }
if (Test-Path $SourceStaging)  { $sources += $SourceStaging  }

if ($sources.Count -eq 0) {
    Write-Host "❌ 源目录不存在，请检查路径" -ForegroundColor Red
    exit 1
}

foreach ($src in $sources) {
    Get-ChildItem -Path $src -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
        $file = $_
        $stats.Scanned++

        # --- 检查是否为垃圾 ---
        if (Test-IsJunk -File $file) {
            $stats.Blocked++
            $reason = "junk file (blacklist match)"
            if ($DryRun) {
                Write-Host "  🚫 [BLOCK] $($file.Name) -> $reason" -ForegroundColor DarkGray
            } else {
                $dest = Join-Path $GraveyardPath $file.Name
                $counter = 1
                while (Test-Path $dest) {
                    $dest = Join-Path $GraveyardPath "$($file.BaseName)_dup_$counter$($file.Extension)"
                    $counter++
                }
                try {
                    Move-Item -Path $file.FullName -Destination $dest -Force
                    Write-Host "  💀 [$reason] $($file.Name) -> L0_graveyard" -ForegroundColor Red
                    "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | BLOCKED | $($file.FullName) | $reason" | Out-File -FilePath $LogPath -Append -Encoding UTF8
                } catch {
                    $stats.Errors++
                }
            }
            return
        }

        # --- 计算相对路径，匹配目标子目录 ---
        $relPath = $file.FullName.Substring($src.Length + 1)
        $targetDir = Get-TargetSubdir -RelativePath $relPath

        if ([string]::IsNullOrEmpty($targetDir)) {
            $stats.Unmapped++
            if (-not $DryRun) {
                Write-Host "  ⚠️ [UNMAPPED] $relPath (放入 _staging 根目录)" -ForegroundColor Yellow
                $destDir = $DestStaging
                if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
                $destFile = Join-Path $destDir $file.Name
                Copy-Item -Path $file.FullName -Destination $destFile -Force
                # 补全 M1 头
                if ($file.Extension -eq '.md') { Add-M1Header -FilePath $destFile -Domain "unknown" }
                $stats.Migrated++
            }
            return
        }

        # --- 合法文件，准备迁移 ---
        $destDir = Join-Path $DestStaging $targetDir
        if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }

        $destFile = Join-Path $destDir $file.Name

        # 处理重名
        if (Test-Path $destFile) {
            $counter = 1
            while (Test-Path $destFile) {
                $destFile = Join-Path $destDir "$($file.BaseName)_v$counter$($file.Extension)"
                $counter++
            }
        }

        if ($DryRun) {
            Write-Host "  ✅ [MIGRATE] $relPath -> $targetDir\" -ForegroundColor Green
        } else {
            try {
                Copy-Item -Path $file.FullName -Destination $destFile -Force
                # MD 文件补全 M1 头
                if ($file.Extension -eq '.md') { Add-M1Header -FilePath $destFile -Domain $targetDir }
                $stats.Migrated++
                Write-Host "  ➡️ $relPath -> $targetDir\" -ForegroundColor Cyan
                "$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | MIGRATED | $($file.FullName) -> $destFile" | Out-File -FilePath $LogPath -Append -Encoding UTF8
            } catch {
                $stats.Errors++
                Write-Host "  ❌ Error: $($file.Name) - $_" -ForegroundColor Red
            }
        }
    }
}

# ===== 执行摘要 =====
$duration = (Get-Date) - $startTime
Write-Host "`n=========================================" -ForegroundColor Cyan
if ($DryRun) {
    Write-Host "🧪 DRY RUN 完成（未移动任何文件）" -ForegroundColor Yellow
} else {
    Write-Host "✅ 迁移完成！" -ForegroundColor Green
}
Write-Host "-----------------------------------------"
Write-Host "扫描文件数:   $($stats.Scanned)"
Write-Host "成功迁移:     $($stats.Migrated)" -ForegroundColor Green
Write-Host "拦截(L0垃圾): $($stats.Blocked)" -ForegroundColor Red
Write-Host "未映射域:     $($stats.Unmapped)" -ForegroundColor Yellow
Write-Host "错误数:       $($stats.Errors)" -ForegroundColor Red
Write-Host "执行耗时:     $($duration.TotalSeconds) 秒"
Write-Host "=========================================" -ForegroundColor Cyan

# 日志摘要
$summary = "$(Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | SUMMARY | DryRun: $DryRun | Scanned: $($stats.Scanned) | Migrated: $($stats.Migrated) | Blocked: $($stats.Blocked) | Unmapped: $($stats.Unmapped) | Errors: $($stats.Errors) | Duration: $($duration.TotalSeconds)s"
$summary | Out-File -FilePath $LogPath -Append -Encoding UTF8