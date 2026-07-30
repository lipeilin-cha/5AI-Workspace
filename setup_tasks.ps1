# ============================================================
# WinClaw 静默定时任务部署脚本 v1.0
# 说明：将 34 个核心脚本配置为无人值守定时任务
# 运行要求：管理员权限
# 日志位置：C:\WinClaw_Vault\logs\tasks\
# ============================================================

# 配置
$WINCLAW_HOME = "C:\WinClaw_Vault"
$PYTHON = "python"
$LOG_DIR = "$WINCLAW_HOME\logs\tasks"

# 创建日志目录
New-Item -ItemType Directory -Force -Path $LOG_DIR | Out-Null

# 任务定义：Name, Script, Cron表达式, 优先级
$tasks = @(
    # ===== P0：每5分钟 =====
    @{ Name = "WinClaw-Heartbeat"; Script = "health_probe.py"; Trigger = "*/5 * * * *"; Desc = "心跳探针" },
    @{ Name = "WinClaw-Watchdog"; Script = "restore_golden.py --watch"; Trigger = "*/5 * * * *"; Desc = "零空窗守护" },
    
    # ===== P0：每日 =====
    @{ Name = "WinClaw-DailyHealth"; Script = "full_selfcheck.py --quick"; Trigger = "30 8 * * *"; Desc = "每日健康快照" },
    @{ Name = "WinClaw-KnowledgeHealth"; Script = "knowledge_health_check.py"; Trigger = "0 8 * * *"; Desc = "知识库健康检查" },
    @{ Name = "WinClaw-Canary"; Script = "canary_scorer.py"; Trigger = "0 9 * * *"; Desc = "金丝雀测试" },
    @{ Name = "WinClaw-Harvest"; Script = "trigger_evolution.py"; Trigger = "0 18 * * *"; Desc = "日终收割" },
    @{ Name = "WinClaw-GitBackup"; Script = "backup_git.py"; Trigger = "0 23 * * *"; Desc = "Git自动备份" },
    @{ Name = "WinClaw-LogCleaner"; Script = "log_cleaner.py"; Trigger = "30 23 * * *"; Desc = "日志清理" },
    @{ Name = "WinClaw-FAQ"; Script = "faq_incubator.py"; Trigger = "0 2 * * *"; Desc = "FAQ孵化" },
    
    # ===== P1：每周 =====
    @{ Name = "WinClaw-Dream"; Script = "dream_processor.py"; Trigger = "0 3 * * 0"; Desc = "梦境提炼" },
    @{ Name = "WinClaw-RebuildIndex"; Script = "rebuild_cross_index.py"; Trigger = "0 3 * * 1"; Desc = "索引重建" },
    @{ Name = "WinClaw-OrphanTracker"; Script = "orphan_node_tracker.py"; Trigger = "0 4 * * 1"; Desc = "孤立节点追踪" },
    @{ Name = "WinClaw-ConsistencyCheck"; Script = "consistency_check.py --report"; Trigger = "0 5 * * 1"; Desc = "一致性校验" },
    
    # ===== P2：每月 =====
    @{ Name = "WinClaw-Par2Check"; Script = "par2_check.py --verify"; Trigger = "0 3 1 * *"; Desc = "Par2完整性校验" },
    @{ Name = "WinClaw-FinopsReport"; Script = "finops_report.py --monthly"; Trigger = "0 4 1 * *"; Desc = "成本报表" },
    @{ Name = "WinClaw-MemoryCompress"; Script = "memory_compress.py"; Trigger = "0 3 28 * *"; Desc = "记忆压缩" },
    
    # ===== P2：按需触发（无定时，仅注册为手动触发） =====
    @{ Name = "WinClaw-EmergencyKill"; Script = "emergency_kill.py"; Trigger = "manual"; Desc = "紧急杀进程" },
    @{ Name = "WinClaw-AutoFixP0"; Script = "auto_fix_p0.py"; Trigger = "manual"; Desc = "P0自动修复" },
    @{ Name = "WinClaw-SafetyCheck"; Script = "safety_check.py"; Trigger = "manual"; Desc = "安全沙箱" },
    @{ Name = "WinClaw-KnowledgeMap"; Script = "knowledge_map.py"; Trigger = "manual"; Desc = "知识地图生成" },
    @{ Name = "WinClaw-IsolationCheck"; Script = "isolation_check.py"; Trigger = "manual"; Desc = "隔离舱校验" },
    @{ Name = "WinClaw-HumanCommitRatio"; Script = "human_commit_ratio.py"; Trigger = "manual"; Desc = "人类提交占比" },
    @{ Name = "WinClaw-HybridSearch"; Script = "hybrid_search.py"; Trigger = "manual"; Desc = "混合检索" }
)

# ============================================================
# 辅助函数：Cron 转 Windows 计划任务参数
# ============================================================
function Convert-CronToSchTasks {
    param($Cron)
    
    if ($Cron -eq "manual") { return "manual" }
    
    $parts = $Cron -split " "
    if ($parts.Count -ne 5) { return $null }
    
    $min = $parts[0]; $hour = $parts[1]; $day = $parts[2]; $month = $parts[3]; $dow = $parts[4]
    
    # 每5分钟
    if ($min -eq "*/5") { return "/sc minute /mo 5" }
    
    # 每天
    if ($day -eq "*" -and $month -eq "*" -and $dow -eq "*") {
        $h = $hour.PadLeft(2,'0')
        $m = $min.PadLeft(2,'0')
        return "/sc daily /st ${h}:${m}"
    }
    
    # 每周
    if ($day -eq "*" -and $month -eq "*" -and $dow -ne "*") {
        $dowMap = @{"0"="SUN";"1"="MON";"2"="TUE";"3"="WED";"4"="THU";"5"="FRI";"6"="SAT"}
        $dowName = $dowMap[$dow]
        if (-not $dowName) { return $null }
        $h = $hour.PadLeft(2,'0')
        $m = $min.PadLeft(2,'0')
        return "/sc weekly /d $dowName /st ${h}:${m}"
    }
    
    # 每月（指定日）
    if ($day -ne "*" -and $month -eq "*" -and $dow -eq "*") {
        $h = $hour.PadLeft(2,'0')
        $m = $min.PadLeft(2,'0')
        return "/sc monthly /d $day /st ${h}:${m}"
    }
    
    # 每月（指定日+月）
    if ($day -ne "*" -and $month -ne "*" -and $dow -eq "*") {
        $h = $hour.PadLeft(2,'0')
        $m = $min.PadLeft(2,'0')
        return "/sc monthly /d $day /m $month /st ${h}:${m}"
    }
    
    return $null
}

# ============================================================
# 主执行逻辑
# ============================================================
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  WinClaw 静默定时任务部署" -ForegroundColor Cyan
Write-Host "  日志目录: $LOG_DIR" -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 检查管理员权限
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "[ERROR] 请以管理员身份运行此脚本！" -ForegroundColor Red
    Write-Host "        右键点击 PowerShell → 以管理员身份运行" -ForegroundColor Yellow
    exit 1
}

# 删除已有任务（可选）
$existing = schtasks /query /tn "WinClaw-*" /fo list 2>$null | Select-String "TaskName"
if ($existing) {
    Write-Host "[清理] 删除已有 WinClaw 任务..." -ForegroundColor Yellow
    schtasks /delete /tn "WinClaw-*" /f 2>$null
}

$success = 0
$failed = 0
$skipped = 0

foreach ($t in $tasks) {
    $taskName = $t.Name
    $script = $t.Script
    $trigger = $t.Trigger
    $desc = $t.Desc
    
    $scriptPath = "$WINCLAW_HOME\tools\$script"
    $logFile = "$LOG_DIR\$taskName.log"
    
    # 检查脚本是否存在
    if (-not (Test-Path $scriptPath)) {
        Write-Host "[跳过] $taskName (脚本不存在: $script)" -ForegroundColor Yellow
        $skipped++
        continue
    }
    
    # 手动任务：只创建任务，不设置触发器
    if ($trigger -eq "manual") {
        $cmd = "$PYTHON `"$scriptPath`" >> `"$logFile`" 2>&1"
        schtasks /create /tn "$taskName" /tr "$cmd" /ru SYSTEM /rl HIGHEST /f 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] $taskName ($desc) - 手动触发" -ForegroundColor Green
            $success++
        } else {
            Write-Host "[FAIL] $taskName" -ForegroundColor Red
            $failed++
        }
        continue
    }
    
    # 转换触发器
    $triggerParam = Convert-CronToSchTasks $trigger
    if (-not $triggerParam) {
        Write-Host "[跳过] $taskName (无法解析触发器: $trigger)" -ForegroundColor Yellow
        $skipped++
        continue
    }
    
    # 构建命令
    $cmd = "$PYTHON `"$scriptPath`" >> `"$logFile`" 2>&1"
    
    # 创建计划任务
    $createCmd = "schtasks /create /tn `"$taskName`" /tr `"$cmd`" $triggerParam /ru SYSTEM /rl HIGHEST /f 2>&1"
    $result = Invoke-Expression $createCmd
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] $taskName ($desc) - $trigger" -ForegroundColor Green
        $success++
    } else {
        Write-Host "[FAIL] $taskName : $result" -ForegroundColor Red
        $failed++
    }
}

# ============================================================
# 输出结果
# ============================================================
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  部署完成" -ForegroundColor Cyan
Write-Host "  成功: $success  失败: $failed  跳过: $skipped" -ForegroundColor $(if($failed -eq 0){"Green"}else{"Yellow"})
Write-Host "  日志目录: $LOG_DIR" -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 显示任务状态
Write-Host "当前 WinClaw 任务状态：" -ForegroundColor Yellow
schtasks /query /tn "WinClaw-*" /fo table

Write-Host ""
Write-Host "[提示] 查看日志: Get-ChildItem $LOG_DIR" -ForegroundColor Gray
Write-Host "[提示] 手动触发: schtasks /run /tn `"WinClaw-任务名`"" -ForegroundColor Gray