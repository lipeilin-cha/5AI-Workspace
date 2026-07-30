@echo off
echo [%date% %time%] Starting GitBackup >> "C:\WinClaw_Vault\logs\tasks\WinClaw-GitBackup.log" 2>&1
python "C:\WinClaw_Vault\tools\backup_git.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-GitBackup.log" 2>&1
echo [%date% %time%] Completed GitBackup >> "C:\WinClaw_Vault\logs\tasks\WinClaw-GitBackup.log" 2>&1
