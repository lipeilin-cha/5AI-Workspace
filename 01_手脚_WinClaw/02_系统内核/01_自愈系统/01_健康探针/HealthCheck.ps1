<#
.SYNOPSIS WinClaw 健康探针（完全无窗口版）
.DESCRIPTION 只检查 GUI 进程，不检查 Gateway 端口
#>
$LogFile = "D:\5AI-Workspace\04_运行日志\网关日志\health.log"

function Write-Log {
    param([string]$Msg)
    $t = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "$t $Msg"
    # 只写文件，绝不碰控制台（避免触发蓝窗口）
    try {
        Add-Content -LiteralPath $LogFile -Value $line -Encoding UTF8 -ErrorAction SilentlyContinue
    } catch {}
}

# 检查 WinClaw 进程
$gw = Get-Process "WinClaw" -ErrorAction SilentlyContinue
if (-not $gw) {
    Write-Log "❌ WinClaw 进程不存在，尝试重启..."
    $exe = "C:\Users\lipeilin\AppData\Local\Programs\WinClaw\WinClaw.exe"
    if (Test-Path $exe) {
        # 直接启动 GUI 程序，不通过 cmd.exe（关键！）
        Start-Process -FilePath $exe -WindowStyle Normal
        Write-Log "✅ WinClaw 重启指令已发送"
    } else {
        Write-Log "❌ 找不到 WinClaw.exe: $exe"
    }
} else {
    Write-Log "✅ 系统健康（WinClaw 运行中，PID: $($gw.Id -join ',')）"
}