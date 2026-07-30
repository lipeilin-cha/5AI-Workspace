@echo off
echo [%date% %time%] Starting DailyHealth >> "C:\WinClaw_Vault\logs\tasks\WinClaw-DailyHealth.log" 2>&1
python "C:\WinClaw_Vault\tools\full_selfcheck.py --quick" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-DailyHealth.log" 2>&1
echo [%date% %time%] Completed DailyHealth >> "C:\WinClaw_Vault\logs\tasks\WinClaw-DailyHealth.log" 2>&1
