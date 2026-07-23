# ============================================================
# WinClaw SOP Enforcement: Staging Cleaner & Gatekeeper
# Author: WinClaw Architect
# Description: 强制执行 Operational SOP，清理违规文件
# Schedule: Daily
# ============================================================

# --- 初始化 ---
$ErrorActionPreference = "Stop"
$startTime = Get-Date

# 动态获取 Vault 根目录（无论脚本放在哪里都能找到）
$VaultRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$StagingPath = Join-Path $VaultRoot "00_core_brain\_staging"
$QuarantinePath = Join-Path $StagingPath "quarantine"
$GraveyardPath = Join-Path $VaultRoot "00_core_brain\_archive\L0_graveyard"
$LogPath = Join-Path $VaultRoot "00_core_brain\_metrics\sop_enforcement.log"

# 确保目录存在
@($StagingPath, $QuarantinePath, $GraveyardPath, (Split-Path $LogPath -Parent)) | ForEach-Object {
    if (-not (Test-Path $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
}

$scannedCount = 0
$violationCount = 0

Write-Host "🛡️ 启动 SOP 强制执行程序..." -ForegroundColor Cyan
Write-Host "Vault Root: $VaultRoot" -ForegroundColor DarkGray

# --- 核心扫描逻辑 ---
Get-ChildItem -Path $StagingPath -Recurse -File -Exclude "quarantine" | ForEach-Object {
    $file = $_
    $scannedCount++
    $violation = $false
    $reason = ""

    # 规则 1: 文件名长度检查 (>80 chars)
    if ($file.Name.Length -gt 80) {
        $violation = $true
        $reason = "Filename too long (>80 chars)"
    }
    # 规则 2: 包含空格或非法字符
    if ($file.Name -match '\s|\[|\]|\||:' -and $file.Extension -ne '.md') {
        $violation = $true
        $reason = "Illegal characters (space, brackets, colon)"
    }
    # 规则 3: 包含禁止词汇
    if ($file.Name -match 'copy|副本|temp|tmp|final|new|test|~') {
        $violation = $true
        $reason = "Contains forbidden keywords (copy/temp/final/etc)"
    }
    # 规则 4: MD 文件必须有 M1 头 (检查前 5 行是否有 '---')
    if ($file.Extension -eq '.md') {
        $head = Get-Content $file.FullName -TotalCount 5 -ErrorAction SilentlyContinue
        if ($head -notmatch '^---') {
            $violation = $true
            $reason = "Missing M1 Metadata Header (YAML Front Matter)"
        }
    }
    # 规则 5: 超过 7 天未处理的文件 (自动清理)
    if ($file.LastWriteTime -lt (Get-Date).AddDays(-7)) {
        $violation = $true
        $reason = "Stale file (>7 days in _staging)"
    }

    if ($violation) {
        $violationCount++
        $timestamp = $startTime.ToString('yyyy-MM-dd HH:mm:ss')
        $logEntry = "$timestamp | L0_DEATH_PENALTY | $($file.FullName) | Reason: $reason"
        
        Write-Host "💀 $logEntry" -ForegroundColor Red
        $logEntry | Out-File -FilePath $LogPath -Append -Encoding UTF8
        
        # 移动至墓地 (保留证据)
        $destPath = Join-Path $GraveyardPath $file.Name
        $counter = 1
        while (Test-Path $destPath) {
            $destPath = Join-Path $GraveyardPath "$($file.BaseName)_duplicate_$counter$($file.Extension)"
            $counter++
        }
        Move-Item -Path $file.FullName -Destination $destPath -Force
    }
}

# --- L0_graveyard 30天 TTL 清理 ---
$graveyardFiles = Get-ChildItem -Path $GraveyardPath -File -ErrorAction SilentlyContinue
$ttlDeleted = 0
foreach ($gf in $graveyardFiles) {
    if ($gf.LastWriteTime -lt (Get-Date).AddDays(-30)) {
        Remove-Item -Path $gf.FullName -Force
        $ttlDeleted++
    }
}

# --- 执行摘要 ---
$duration = (Get-Date) - $startTime
Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host "📊 执行摘要 (SOP Enforcer)" -ForegroundColor White
Write-Host "-----------------------------------------"
Write-Host "扫描文件数: $scannedCount"
Write-Host "违规文件数: $violationCount" -ForegroundColor Yellow
Write-Host "移至墓地: $violationCount" -ForegroundColor Red
Write-Host "墓地清理(TTL): $ttlDeleted (30天以上)" -ForegroundColor DarkYellow
Write-Host "执行耗时: $($duration.TotalSeconds) 秒"
Write-Host "=========================================" -ForegroundColor Cyan

# 记录摘要到日志
"$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | SUMMARY | Scanned: $scannedCount | Violations: $violationCount | TTL_Deleted: $ttlDeleted | Duration: $($duration.TotalSeconds)s" | Out-File -FilePath $LogPath -Append -Encoding UTF8