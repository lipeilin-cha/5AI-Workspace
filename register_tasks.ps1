# ============================================================
# WinClaw 定时任务注册脚本（修正版）
# 使用批处理包装器，解决 schtasks 重定向问题
# ============================================================

$WINCLAW_HOME = "C:\WinClaw_Vault"
$BIN_DIR = "$WINCLAW_HOME\bin"

# 创建日志目录
New-Item -ItemType Directory -Force -Path "$WINCLAW_HOME\logs\tasks" | Out-Null

# 任务定义：Name, 触发器(Cron), 描述
$tasks = @(
    # ===== P0：每5分钟 =====
    @{ Name = "Heartbeat"; Trigger = "*/5 * * * *"; Desc = "心跳探针" },
    @{ Name = "Watchdog"; Trigger = "*/5 * * * *"; Desc = "零空窗守护" },
    # ===== P0：每日 =====
    @{ Name = "DailyHealth"; Trigger = "30 8 * * *"; Desc = "每日健康快照" },
    @{ Name = "KnowledgeHealth"; Trigger = "0 8 * * *"; Desc = "知识库健康检查" },
    @{ Name = "Canary"; Trigger = "0 9 * * *"; Desc = "金丝雀测试" },
    @{ Name = "Harvest"; Trigger = "0 18 * * *"; Desc = "日终收割" },
    @{ Name = "GitBackup"; Trigger = "0 23 * * *"; Desc = "Git自动备份" },
    @{ Name = "LogCleaner"; Trigger = "30 23 * * *"; Desc = "日志清理" },
    @{ Name = "FAQ"; Trigger = "0 2 * * *"; Desc = "FAQ孵化" },
    # ===== P1：每周 =====
    @{ Name = "Dream"; Trigger = "0 3 * * 0"; Desc = "梦境提炼" },
    @{ Name = "RebuildIndex"; Trigger = "0 3 * * 1"; Desc = "索引重建" },
    @{ Name = "OrphanTracker"; Trigger = "0 4 * * 1"; Desc = "孤立节点追踪" },
    # ===== P2：每月 =====
    @{ Name = "MemoryCompress"; Trigger = "0 3 28 * *"; Desc = "记忆压缩" },
    # ===== 手动触发 =====
    @{ Name = "EmergencyKill"; Trigger = "manual"; Desc = "紧急杀进程" },
    @{ Name = "AutoFixP0"; Trigger = "manual"; Desc = "P0自动修复" },
    @{ Name = "SafetyCheck"; Trigger = "manual"; Desc = "安全沙箱" },
    @{ Name = "KnowledgeMap"; Trigger = "manual"; Desc = "知识地图生成" },
    @{ Name = "IsolationCheck"; Trigger = "manual"; Desc = "隔离舱校验" },
    @{ Name = "HumanCommitRatio"; Trigger = "manual"; Desc = "人类提交占比" },
    @{ Name = "HybridSearch"; Trigger = "manual"; Desc = "混合检索" }
)

function Convert-CronToSchTasks {
    param($Cron)
    if ($Cron -eq "manual") { return "manual" }
    $parts = $Cron -split " "
    if ($parts.Count -ne 5) { return $null }
    $min = $parts[0]; $hour = $parts[1]; $day = $parts[2]; $month = $parts[3]; $dow = $parts[4]
    if ($min -eq "*/5") { return "/sc minute /mo 5" }
    if ($day -eq "*" -and $month -eq "*" -and $dow -eq "*") {
        $h = $hour.PadLeft(2,'0'); $m = $min.PadLeft(2,'0')
        return "/sc daily /st ${h}:${m}"
    }
    if ($day -eq "*" -and $month -eq "*" -and $dow -ne "*") {
        $dowMap = @{"0"="SUN";"1"="MON";"2"="TUE";"3"="WED";"4"="THU";"5"="FRI";"6"="SAT"}
        $dowName = $dowMap[$dow]
        if (-not $dowName) { return $null }
        $h = $hour.PadLeft(2,'0'); $m = $min.PadLeft(2,'0')
        return "/sc weekly /d $dowName /st ${h}:${m}"
    }
    if ($day -ne "*" -and $month -eq "*" -and $dow -eq "*") {
        $h = $hour.PadLeft(2,'0'); $m = $min.PadLeft(2,'0')
        return "/sc monthly /d $day /st ${h}:${m}"
    }
    if ($day -ne "*" -and $month -ne "*" -and $dow -eq "*") {
        $h = $hour.PadLeft(2,'0'); $m = $min.PadLeft(2,'0')
        return "/sc monthly /d $day /m $month /st ${h}:${m}"
    }
    return $null
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  WinClaw 定时任务注册（修正版）" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 删除已有任务
schtasks /delete /tn "WinClaw-*" /f 2>$null

$success = 0; $failed = 0

foreach ($t in $tasks) {
    $taskName = "WinClaw-$($t.Name)"
    $batPath = "$BIN_DIR\$taskName.bat"
    $trigger = $t.Trigger
    $desc = $t.Desc
    
    # 检查批处理文件是否存在
    if (-not (Test-Path $batPath)) {
        Write-Host "[跳过] $taskName (批处理不存在)" -ForegroundColor Yellow
        continue
    }
    
    if ($trigger -eq "manual") {
        # 手动任务：只创建任务不设置触发器
        schtasks /create /tn "$taskName" /tr "$batPath" /ru SYSTEM /rl HIGHEST /f 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] $taskName ($desc) - 手动触发" -ForegroundColor Green
            $success++
        } else {
            Write-Host "[FAIL] $taskName" -ForegroundColor Red
            $failed++
        }
        continue
    }
    
    $triggerParam = Convert-CronToSchTasks $trigger
    if (-not $triggerParam) {
        Write-Host "[跳过] $taskName (触发器解析失败: $trigger)" -ForegroundColor Yellow
        continue
    }
    
    # 创建计划任务（指向批处理文件）
    schtasks /create /tn "$taskName" /tr "$batPath" $triggerParam /ru SYSTEM /rl HIGHEST /f 2>&1 | Out-Null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] $taskName ($desc) - $trigger" -ForegroundColor Green
        $success++
    } else {
        Write-Host "[FAIL] $taskName" -ForegroundColor Red
        $failed++
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  注册完成" -ForegroundColor Cyan
Write-Host "  成功: $success  失败: $failed" -ForegroundColor $(if($failed -eq 0){"Green"}else{"Yellow"})
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 验证
schtasks /query /tn "WinClaw-*" /fo table