# ============================================================
# WinClaw SOP Task Installer (One-Click)
# Author: WinClaw Architect
# Description: 一键安装全部 SOP 定时任务
# Usage: 以管理员身份运行 PowerShell，执行此脚本
# ============================================================

$ErrorActionPreference = "Stop"

# 动态获取 Vault 根目录
$VaultRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$ScriptDir = Join-Path $VaultRoot "01_winclaw_core\scripts"

Write-Host "🚀 WinClaw SOP 定时任务安装器" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Vault Root: $VaultRoot" -ForegroundColor White
Write-Host "Script Dir: $ScriptDir" -ForegroundColor White
Write-Host ""

# 检查是否以管理员身份运行
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "❌ 错误: 必须以管理员身份运行 PowerShell！" -ForegroundColor Red
    Write-Host "   请右键 PowerShell → 以管理员身份运行，再执行此脚本。" -ForegroundColor Yellow
    Read-Host "按回车退出"
    exit 1
}

# 检查脚本文件是否存在
$requiredScripts = @('sop_enforcer.ps1', 'l0_reaper.ps1', 'vault_health_report.ps1')
foreach ($script in $requiredScripts) {
    $path = Join-Path $ScriptDir $script
    if (-not (Test-Path $path)) {
        Write-Host "❌ 缺少脚本: $script" -ForegroundColor Red
        Write-Host "   期望路径: $path" -ForegroundColor Yellow
        Read-Host "按回车退出"
        exit 1
    }
}

Write-Host "✅ 所有脚本文件检查通过" -ForegroundColor Green
Write-Host ""

# --- 定义 3 个定时任务 ---
$tasks = @(
    @{
        Name        = "WinClaw_SOP_Enforcer"
        Description = "每日 SOP 门禁：清理 _staging 违规文件 + L0_graveyard 30天TTL"
        Script      = "sop_enforcer.ps1"
        Trigger     = "Daily @ 03:00"
        Schedule   = "Daily"
        Time        = "03:00"
    },
    @{
        Name        = "WinClaw_L0_Reaper"
        Description = "每日 L0 死刑收割器：扫描并收割违规文件"
        Script      = "l0_reaper.ps1"
        Trigger     = "Daily @ 03:30"
        Schedule   = "Daily"
        Time        = "03:30"
    },
    @{
        Name        = "WinClaw_Vault_Health"
        Description = "每周一 Vault 健康体检报告"
        Script      = "vault_health_report.ps1"
        Trigger     = "Weekly Monday @ 04:00"
        Schedule   = "Weekly"
        Time        = "04:00"
    }
)

$installed = 0
$failed = 0

foreach ($task in $tasks) {
    $scriptPath = Join-Path $ScriptDir $task.Script
    $taskName = $task.Name

    # 删除同名旧任务（如果存在）
    $existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
    if ($null -ne $existing) {
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
        Write-Host "  🗑️  已移除旧任务: $taskName" -ForegroundColor DarkGray
    }

    # 创建触发器
    if ($task.Schedule -eq "Daily") {
        $trigger = New-ScheduledTaskTrigger -Daily -At $task.Time
    } else {
        $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At $task.Time
    }

    # 创建动作
    $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`""

    # 创建任务设置
    $settings = New-ScheduledTaskSettingsSet `
        -StartWhenAvailable `
        -RunOnlyIfNetworkAvailable:$false `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

    # 注册任务（使用当前用户，最高权限）
    try {
        Register-ScheduledTask `
            -TaskName $taskName `
            -Description $task.Description `
            -Trigger $trigger `
            -Action $action `
            -Settings $settings `
            -RunLevel Highest `
            -ErrorAction Stop | Out-Null

        Write-Host "  ✅ 已安装: $taskName ($($task.Trigger))" -ForegroundColor Green
        $installed++
    }
    catch {
        Write-Host "  ❌ 失败: $taskName - $_" -ForegroundColor Red
        $failed++
    }
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "📊 安装结果" -ForegroundColor White
Write-Host "-----------------------------------------"
Write-Host "  成功安装: $installed 个任务" -ForegroundColor Green
if ($failed -gt 0) {
    Write-Host "  安装失败: $failed 个任务" -ForegroundColor Red
}
Write-Host ""

# --- 询问是否立即测试运行 ---
$test = Read-Host "是否立即测试运行 sop_enforcer.ps1？(Y/N)"
if ($test -eq 'Y' -or $test -eq 'y') {
    Write-Host ""
    Write-Host "🧪 测试运行中..." -ForegroundColor Cyan
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $ScriptDir "sop_enforcer.ps1")
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "📋 后续操作提示:" -ForegroundColor White
Write-Host "  1. 打开任务计划程序: 按 Win+R，输入 taskschd.msc"
Write-Host "  2. 查看任务: 任务计划程序库 → WinClaw_*"
Write-Host "  3. 手动运行: 右键任务 → 运行"
Write-Host "  4. 查看日志: $VaultRoot\00_core_brain\_metrics\"
Write-Host ""
Write-Host "✅ 安装完成！Vault 自动化门禁已部署。" -ForegroundColor Green
Read-Host "按回车退出"
