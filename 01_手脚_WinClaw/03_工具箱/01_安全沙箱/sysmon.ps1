# sysmon.ps1 — 系统监控脚本

$Root = "D:\5AI-Workspace"
$Now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

# 磁盘检查
$Disk = Get-PSDrive D | Select-Object Used,Free
$DiskGB = [math]::Round($Disk.Free/1GB,1)

# Git 检查
Push-Location $Root
$GitStatus = git status --porcelain 2>$null
$Modified = ($GitStatus | Measure-Object).Count
Pop-Location

# 智能体心跳检查
$AgentDirs = @(
    "$Root\合同管理库\memory\",
    "$Root\采购管理库\memory\",
    "$Root\投标管理库\memory\",
    "$Root\经营分析库\memory\"
)
$HBChecks = @()
foreach ($Dir in $AgentDirs) {
    $LatestFile = Get-ChildItem $Dir -Filter "*.md" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($LatestFile) {
        $Age = [math]::Round(((Get-Date) - $LatestFile.LastWriteTime).TotalHours, 1)
        $HBChecks += "$($Dir.Split('\')[-3]): ${Age}h ago"
    } else {
        $HBChecks += "$($Dir.Split('\')[-3]): NO LOGS"
    }
}

# audit.log 检查
$AuditLog = "$Root\cross_index\audit.log"
if (Test-Path $AuditLog) {
    $AuditAge = [math]::Round(((Get-Date) - (Get-Item $AuditLog).LastWriteTime).TotalHours, 1)
} else {
    $AuditAge = -1
}

# 输出
Write-Host "=== WinClaw 系统监控 === ($Now)" -ForegroundColor Cyan
Write-Host ""
Write-Host "DISK: D盘 剩余 ${DiskGB}GB" -ForegroundColor $(if($DiskGB -lt 5){'Red'}else{'Green'})
Write-Host "GIT: ${Modified} 个修改文件" -ForegroundColor Yellow
Write-Host "AUDIT: audit.log ${AuditAge}h 前更新" -ForegroundColor $(if($AuditAge -gt 24){'Red'}else{'Green'})
Write-Host ""
Write-Host "=== 智能体心跳 ==="
foreach ($hb in $HBChecks) {
    $color = if($hb -match "NO LOGS" -or ([double]($hb -replace '.*?(\d+\.?\d*)h.*','$1')) -gt 24){'Red'}else{'Green'}
    Write-Host "  $hb" -ForegroundColor $color
}

# 写入状态报告
$ReportPath = "$Root\cross_index\status-report.md"
$ReportContent = @"
# 系统状态报告 — $Now

## 系统资源
- D盘剩余: ${DiskGB}GB
- Git 修改文件: $Modified

## 智能体心跳
$($HBChecks -join "`n")

## 审计日志
- 最后更新: ${AuditAge}h 前
- 状态: $(if($AuditAge -gt 24){'⚠️ 超 24h 未更新'}else{'✅ 正常'})

## 告警状态
$(if($DiskGB -lt 5){'- 🔴 D盘剩余不足 5GB'}
   if($AuditAge -gt 24){'- 🟡 audit.log 超 24h 无更新'}
   else{'- ✅ 无异常'})
"@
Set-Content -Path $ReportPath -Value $ReportContent -Encoding UTF8

Write-Host ""
Write-Host "Status report saved to: $ReportPath"
