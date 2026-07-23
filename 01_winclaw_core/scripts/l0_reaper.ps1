# ============================================================
# WinClaw L0 Death Penalty Reaper
# Author: WinClaw Architect
# Description: 扫描全 Vault，对违规文件执行 L0 死刑
# Schedule: Daily @ 03:30 (在 sop_enforcer 之后)
# ============================================================

$ErrorActionPreference = "Stop"
$startTime = Get-Date

# 动态获取 Vault 根目录
$VaultRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$StagingPath = Join-Path $VaultRoot "00_core_brain\_staging"
$GraveyardPath = Join-Path $VaultRoot "00_core_brain\_archive\L0_graveyard"
$LogPath = Join-Path $VaultRoot "00_core_brain\_metrics\l0_reaper.log"

# 确保目录存在
@($GraveyardPath, (Split-Path $LogPath -Parent)) | ForEach-Object {
    if (-not (Test-Path $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
}

$reapedCount = 0
$fingerprintDb = Join-Path $GraveyardPath "_fingerprints.txt"

Write-Host "💀 启动 L0 死刑收割器..." -ForegroundColor DarkRed
Write-Host "Vault Root: $VaultRoot" -ForegroundColor DarkGray

# 加载已有指纹库（防止同一文件被反复导入）
$knownFingerprints = @{}
if (Test-Path $fingerprintDb) {
    Get-Content $fingerprintDb -ErrorAction SilentlyContinue | ForEach-Object {
        $knownFingerprints[$_] = $true
    }
}

# 定义 L0 判定规则
function Test-L0Violation {
    param($FilePath, $RelativePath)

    # 规则 1: 路径包含禁止关键词
    $forbiddenInPath = @('temp', 'tmp', 'cache', 'debug', 'test_', '_test', '\.git\', '\.obsidian\\', '\__pycache__\\')
    foreach ($kw in $forbiddenInPath) {
        if ($RelativePath -match $kw) { return "Path contains forbidden keyword: $kw" }
    }

    # 规则 2: 文件名包含禁止词汇
    $forbiddenInName = @('copy', '副本', 'temp', 'tmp', 'final', 'draft', '草稿', '~', '.bak', '.backup')
    foreach ($kw in $forbiddenInName) {
        if ($FilePath.Name -match [regex]::Escape($kw)) { return "Filename contains forbidden keyword: $kw" }
    }

    # 规则 3: 无扩展名文件（且不是特殊文件）
    if ([string]::IsNullOrEmpty($FilePath.Extension) -and $FilePath.Name -notmatch '^\.') {
        return "No file extension"
    }

    # 规则 4: 已知垃圾扩展名
    $junkExts = @('.pyc', '.pyo', '.obj', '.lib', '.cache')
    if ($junkExts -contains $FilePath.Extension.ToLower()) {
        return "Junk file extension: $($FilePath.Extension)"
    }

    return $null
}

# 扫描 _staging 全目录
Get-ChildItem -Path $StagingPath -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
    $file = $_
    $relativePath = $file.FullName.Substring($StagingPath.Length + 1)

    $violation = Test-L0Violation -FilePath $file -RelativePath $relativePath
    if ($null -eq $violation) { return }

    # 计算指纹
    $sha256 = Get-FileHash -Path $file.FullName -Algorithm SHA256 -ErrorAction SilentlyContinue
    if ($null -ne $sha256) {
        $fingerprint = $sha256.Hash
        if ($knownFingerprints.ContainsKey($fingerprint)) {
            Write-Host "  跳过(已知指纹): $relativePath" -ForegroundColor DarkGray
            return
        }
        $fingerprint | Out-File -FilePath $fingerprintDb -Append -Encoding UTF8
        $knownFingerprints[$fingerprint] = $true
    }

    # 执行死刑：移至墓地
    $reapedCount++
    $timestamp = $startTime.ToString('yyyy-MM-dd HH:mm:ss')
    $logEntry = "$timestamp | L0_REAPED | $($file.FullName) | Reason: $violation"
    Write-Host "💀 $logEntry" -ForegroundColor Red
    $logEntry | Out-File -FilePath $LogPath -Append -Encoding UTF8

    $destPath = Join-Path $GraveyardPath $file.Name
    $counter = 1
    while (Test-Path $destPath) {
        $destPath = Join-Path $GraveyardPath "$($file.BaseName)_reaped_$counter$($file.Extension)"
        $counter++
    }
    Move-Item -Path $file.FullName -Destination $destPath -Force
}

# --- 执行摘要 ---
$duration = (Get-Date) - $startTime
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "📊 执行摘要 (L0 Reaper)" -ForegroundColor White
Write-Host "-----------------------------------------"
Write-Host "  收割文件数: $reapedCount" -ForegroundColor Red
Write-Host "  已知指纹库: $($knownFingerprints.Count) 条" -ForegroundColor DarkYellow
Write-Host "  执行耗时:   $($duration.TotalSeconds) 秒"
Write-Host "=========================================" -ForegroundColor Cyan

"$((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | SUMMARY | Reaped: $reapedCount | KnownFP: $($knownFingerprints.Count) | Duration: $($duration.TotalSeconds)s" | Out-File -FilePath $LogPath -Append -Encoding UTF8
