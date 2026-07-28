# ============================================================
# WinClaw v1.5 仪表盘自动更新脚本
# 用途：每日/每周自动刷新仪表盘数据
# 用法：在 PowerShell 中执行  .\refresh_dashboard.ps1
# ============================================================

$ErrorActionPreference = "Stop"
$root = "C:\WinClaw_Vault"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  WinClaw v1.5 Dashboard Refresh" -ForegroundColor Cyan
Write-Host "  $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: 健康检查
Write-Host "[1/4] 运行 health_check.py..." -ForegroundColor Yellow
try {
    & python "$root\01_winclaw_core\core_kernel\health_check.py" 2>&1 | Tee-Object -FilePath "$root\_metrics\logs\health_check_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
    Write-Host "      ✅ 健康检查完成" -ForegroundColor Green
} catch {
    Write-Host "      ⚠️  health_check.py 执行异常：$_" -ForegroundColor Red
}

# Step 2: 认知映射（图谱刷新）
Write-Host "[2/4] 运行 cognitive_mapper.py..." -ForegroundColor Yellow
try {
    & python "$root\01_winclaw_core\core_kernel\cognitive_mapper.py" 2>&1 | Tee-Object -FilePath "$root\_metrics\logs\cognitive_mapper_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
    Write-Host "      ✅ 知识图谱已刷新" -ForegroundColor Green
} catch {
    Write-Host "      ⚠️  cognitive_mapper.py 执行异常：$_" -ForegroundColor Red
}

# Step 3: 完整性检查
Write-Host "[3/4] 运行 integrity_check.py..." -ForegroundColor Yellow
try {
    & python "$root\01_winclaw_core\core_kernel\integrity_check.py" 2>&1 | Tee-Object -FilePath "$root\_metrics\logs\integrity_check_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
    Write-Host "      ✅ 完整性检查完成" -ForegroundColor Green
} catch {
    Write-Host "      ⚠️  integrity_check.py 执行异常：$_" -ForegroundColor Red
}

# Step 4: Git 状态快照
Write-Host "[4/4] 记录 Git 状态快照..." -ForegroundColor Yellow
$gitStatus = & git -C $root status 2>&1
$gitLog = & git -C $root log --oneline -5 2>&1
$snapshot = @"
# WinClaw Git Snapshot - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')

## Git Status
$($gitStatus | ForEach-Object { "> $_" })

## Recent Commits
$($gitLog | ForEach-Object { "> $_" })
"@
$snapshot | Out-File -FilePath "$root\_metrics\logs\git_snapshot_$(Get-Date -Format 'yyyyMMdd').md" -Encoding UTF8
Write-Host "      ✅ 快照已保存" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ✅ 仪表盘数据刷新完成" -ForegroundColor Green
Write-Host "  📁 日志目录：_metrics\logs\" -ForegroundColor Cyan
Write-Host "  📊 图谱目录：wiki\maps\" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
