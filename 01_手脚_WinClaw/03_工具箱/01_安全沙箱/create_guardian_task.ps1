# Create OpenClaw Guardian scheduled task
# This replaces WinClaw-ConfigWatcher

$taskName = "OpenClaw-Guardian"
$pythonExe = "D:\5AI-Workspace\.venv\Scripts\python.exe"
$guardianScript = "D:\5AI-Workspace\tools\openclaw_guardian.py"

# Delete old task
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

# Create: At startup, run guardian --watch
$trigger = New-ScheduledTaskTrigger -AtStartup -RandomDelay (New-TimeSpan -Seconds 10)
$action = New-ScheduledTaskAction -Execute $pythonExe -Argument "$guardianScript --watch"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RunOnlyIfNetworkAvailable -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -User "SYSTEM" -RunLevel Highest -Force

Write-Host "Created task: $taskName"
Write-Host "Schedule: At startup (+10s random delay)"
Write-Host "Command: python openclaw_guardian.py --watch"
