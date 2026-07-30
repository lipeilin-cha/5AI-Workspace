@echo off
echo [%date% %time%] Starting WinClaw-LogCleaner >> "C:\WinClaw_Vault\logs\tasks\WinClaw-LogCleaner.log" 2>&1
python "C:\WinClaw_Vault\tools\log_cleaner.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-LogCleaner.log" 2>&1
echo [%date% %time%] Completed WinClaw-LogCleaner >> "C:\WinClaw_Vault\logs\tasks\WinClaw-LogCleaner.log" 2>&1
