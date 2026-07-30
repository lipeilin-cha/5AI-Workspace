@echo off
echo [%date% %time%] Starting WinClaw-GitBackup >> "C:\WinClaw_Vault\logs\tasks\WinClaw-GitBackup.log" 2>&1
"C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe" "C:\WinClaw_Vault\tools\backup_git.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-GitBackup.log" 2>&1
echo [%date% %time%] Completed WinClaw-GitBackup >> "C:\WinClaw_Vault\logs\tasks\WinClaw-GitBackup.log" 2>&1
