#Requires -Version 5
# WinClaw 存活 Watchdog — 每 5 分钟检查，不在就拉起
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$exe = "C:\Program Files\WinClaw\WinClaw.exe"
$log = Join-Path $env:APPDATA "winclaw\.openclaw\winclaw_watchdog.log"

$ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

if (Get-Process -Name "WinClaw" -ErrorAction SilentlyContinue) {
    Add-Content $log "$ts ✅ WinClaw 运行中"
    exit 0
}

Add-Content $log "$ts ⚠ WinClaw 未运行，正在拉起..."
try {
    Start-Process $exe -WindowStyle Normal
    Add-Content $log "$ts ✅ WinClaw 已拉起"
} catch {
    Add-Content $log "$ts ❌ 拉起失败: $($_.Exception.Message)"
}
