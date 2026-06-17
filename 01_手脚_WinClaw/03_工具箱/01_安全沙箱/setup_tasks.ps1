# WinClaw Guardian 计划任务部署
# 需要以管理员身份运行

$taskNameGuardian = "OpenClaw-Guardian"

$pythonExe = "C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe"
$guardianScript = "D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\01_安全沙箱\openclaw_guardian.py"

# 删除旧任务
Unregister-ScheduledTask -TaskName $taskNameGuardian -Confirm:$false -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "WinClaw-PostRestore" -Confirm:$false -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "WinClaw-ConfigWatcher" -Confirm:$false -ErrorAction SilentlyContinue

# Guardian 守护任务：开机启动，后台常驻
$trigger = New-ScheduledTaskTrigger -AtStartup
$action = New-ScheduledTaskAction -Execute $pythonExe -Argument "`"$guardianScript`" --watch"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $taskNameGuardian -Action $action -Trigger $trigger -Settings $settings -User "SYSTEM" -RunLevel Highest -Force

Write-Host "✅ 已创建计划任务: $taskNameGuardian" -ForegroundColor Green
Write-Host ""
Write-Host "=== 后续操作 ===" -ForegroundColor Cyan
Write-Host "1. 立即启动 Guardian: Start-ScheduledTask -TaskName '$taskNameGuardian'"
Write-Host "2. 查看状态: schtasks /query /tn '$taskNameGuardian'"
Write-Host "3. 查看日志: Get-Content `$env:APPDATA\winclaw\.openclaw\guardian.log -Tail 10"