# WinClaw Daily Inspector v1.2 (Protected)
$LogPath = "C:\WinClaw_Vault\_metrics\logs\daily_inspector.log"
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

"[${Timestamp}] INFO: Daily inspection started." | Out-File $LogPath -Append

# 1. Health Check
if (Test-Path "C:\WinClaw_Vault\01_winclaw_core\core_kernel\health_check.py") {
    Set-Location "C:\WinClaw_Vault"
    python "01_winclaw_core\core_kernel\health_check.py" *>> $LogPath
}

# 2. Cognitive Map Refresh
if (Test-Path "C:\WinClaw_Vault\01_winclaw_core\core_kernel\cognitive_mapper.py") {
    Set-Location "C:\WinClaw_Vault"
    python "01_winclaw_core\core_kernel\cognitive_mapper.py" *>> $LogPath
}

# 3. Git Snapshot (Only commit if there are changes)
Set-Location "C:\WinClaw_Vault"
git add wiki/maps/ 2>$null
git diff --cached --quiet wiki/maps/
if ($LASTEXITCODE -ne 0) {
    git commit -m "auto: daily cognitive snapshot ${Timestamp}" 2>&1 | Out-File $LogPath -Append
}

"[${Timestamp}] INFO: Daily inspection finished." | Out-File $LogPath -Append
