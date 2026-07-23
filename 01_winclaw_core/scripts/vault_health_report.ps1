# ============================================================
# WinClaw Vault Health Report
# Author: WinClaw Architect
# Description: 每周生成 Vault 健康体检报告
# Schedule: Weekly (Every Monday @ 04:00)
# ============================================================

$ErrorActionPreference = "Stop"
$startTime = Get-Date

# 动态获取 Vault 根目录
$VaultRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$ReportPath = Join-Path $VaultRoot "00_core_brain\_metrics\health_report_$(Get-Date -Format 'yyyyMMdd').md"
$StagingPath = Join-Path $VaultRoot "00_core_brain\_staging"
$ApprovedPath = Join-Path $VaultRoot "00_core_brain\_approved"
$ArchivePath = Join-Path $VaultRoot "00_core_brain\_archive"
$GraveyardPath = Join-Path $ArchivePath "L0_graveyard"

# 确保目录存在
@((Split-Path $ReportPath -Parent), $StagingPath, $ApprovedPath, $ArchivePath, $GraveyardPath) | ForEach-Object {
    if (-not (Test-Path $_)) { New-Item -ItemType Directory -Path $_ -Force | Out-Null }
}

Write-Host "🏥 启动 Vault 健康体检..." -ForegroundColor Cyan

# --- 数据采集 ---
$stagingFiles = Get-ChildItem -Path $StagingPath -Recurse -File -ErrorAction SilentlyContinue
$approvedFiles = Get-ChildItem -Path $ApprovedPath -Recurse -File -ErrorAction SilentlyContinue
$archiveFiles = Get-ChildItem -Path $ArchivePath -Recurse -File -ErrorAction SilentlyContinue
$graveyardFiles = Get-ChildItem -Path $GraveyardPath -File -ErrorAction SilentlyContinue

# 按类型统计
function Get-TypeStats($files) {
    $stats = @{}
    foreach ($f in $files) {
        $ext = if ($f.Extension) { $f.Extension.ToLower() } else { '(none)' }
        $stats[$ext] = ($stats[$ext] ?? 0) + 1
    }
    return $stats.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 5
}

$stagingTypes = Get-TypeStats $stagingFiles
$approvedTypes = Get-TypeStats $approvedFiles

# 检查 M1 合规率
$mdInApproved = $approvedFiles | Where-Object { $_.Extension -eq '.md' }
$compliantMd = 0
foreach ($md in $mdInApproved) {
    $head = Get-Content $md.FullName -TotalCount 5 -ErrorAction SilentlyContinue
    if ($head -match '^---') { $compliantMd++ }
}
$m1Compliance = if ($mdInApproved.Count -gt 0) { [math]::Round($compliantMd / $mdInApproved.Count * 100, 1) } else { 100 }

# 检查过期文件（_staging 中超过 3 天未动的）
$staleFiles = $stagingFiles | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-3) }
$staleSizeMB = [math]::Round(($staleFiles | Measure-Object Length -Sum).Sum / 1MB, 2)

# 检查 _approved 中 review_date 到期的文件
$expiringFiles = @()
foreach ($md in $mdInApproved) {
    $content = Get-Content $md.FullName -ErrorAction SilentlyContinue
    $reviewDate = ($content | Select-String -Pattern 'review_date:\s*(\d{4}-\d{2}-\d{2})' | ForEach-Object { $_.Matches.Groups[1].Value })
    if ($reviewDate -and [datetime]::Parse($reviewDate) -lt (Get-Date)) {
        $expiringFiles += $md
    }
}

# 计算总大小
$totalSizeMB = [math]::Round((($stagingFiles + $approvedFiles + $archiveFiles | Measure-Object Length -Sum).Sum / 1MB), 2)

# --- 生成报告 ---
$report = @"
# 🏥 WinClaw Vault 健康体检报告

**生成时间**: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
**Vault 根目录**: `$VaultRoot`
**报告周期**: 本周 ($( (Get-Date).AddDays(-7).ToString('yyyy-MM-dd') ) ~ $(Get-Date -Format 'yyyy-MM-dd') )

---

## 📊 总体概况

| 指标 | 数值 | 状态 |
|:---|:---:|:---:|
| Vault 总大小 | $totalSizeMB MB | ℹ️ |
| _staging 文件数 | $($stagingFiles.Count) | $(if ($stagingFiles.Count -gt 50) { '⚠️ 偏多' } else { '✅' }) |
| _approved 文件数 | $($approvedFiles.Count) | ✅ |
| _archive 文件数 | $($archiveFiles.Count) | ℹ️ |
| L0_graveyard 文件数 | $($graveyardFiles.Count) | $(if ($graveyardFiles.Count -gt 100) { '⚠️ 偏多' } else { '✅' }) |

---

## 📋 M1 元数据合规率

| 指标 | 数值 |
|:---|:---:|
| _approved 中 .md 文件总数 | $($mdInApproved.Count) |
| 含合规 YAML 头的文件数 | $compliantMd |
| **合规率** | **$m1Compliance%** |

$(if ($m1Compliance -lt 80) { "> ⚠️ **警告**: M1 合规率低于 80%，请检查 _approved 中缺少 Front Matter 的文件。" } else { "> ✅ M1 合规率良好。" })

---

## ⏰ 待处理事项

### _staging 中过期文件（>3天未动）
- 数量: $($staleFiles.Count) 个
- 占用空间: $staleSizeMB MB
- 建议: 超过 7 天将被 SOP 门禁自动移至 L0_graveyard

### _approved 中待复审文件（review_date 已到期）
- 数量: $($expiringFiles.Count) 个
$(if ($expiringFiles.Count -gt 0) { "- 文件列表:" ; foreach ($ef in $expiringFiles) { "  - $($ef.FullName.Replace($VaultRoot,''))" } } else { "- 无到期文件 ✅" })

---

## 📁 文件类型分布 Top 5

### _staging
$(if ($stagingTypes) { $stagingTypes | ForEach-Object { "- $($_.Key): $($_.Value)" } } else { "- (空)" })

### _approved
$(if ($approvedTypes) { $approvedTypes | ForEach-Object { "- $($_.Key): $($_.Value)" } } else { "- (空)" })

---

## 🔧 维护建议

1. **清理 _staging**: $($staleFiles.Count) 个过期文件等待处理
2. **复审 _approved**: $($expiringFiles.Count) 个文件 review_date 已到期
3. **检查 L0_graveyard**: $($graveyardFiles.Count) 个文件将在 30 天后被物理删除
4. **下次体检**: $( (Get-Date).AddDays(7).ToString('yyyy-MM-dd') )

---

*本报告由 vault_health_report.ps1 自动生成*
*依据: Operational_SOP.md §5 维护与清理*
"@

# 写入报告
$report | Out-File -FilePath $ReportPath -Encoding UTF8

$duration = (Get-Date) - $startTime

# --- 执行摘要 ---
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "📊 执行摘要 (Vault Health Report)" -ForegroundColor White
Write-Host "-----------------------------------------"
Write-Host "  Vault 总大小:    $totalSizeMB MB"
Write-Host "  _staging 文件:   $($stagingFiles.Count)"
Write-Host "  _approved 文件:  $($approvedFiles.Count)"
Write-Host "  M1 合规率:       $m1Compliance%"
Write-Host "  过期文件:         $($staleFiles.Count)"
Write-Host "  到期复审文件:     $($expiringFiles.Count)"
Write-Host "  报告已保存:       $ReportPath"
Write-Host "  执行耗时:         $($duration.TotalSeconds) 秒"
Write-Host "=========================================" -ForegroundColor Cyan
