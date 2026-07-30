@echo off
echo [%date% %time%] Starting WinClaw-DailyHealth >> "C:\WinClaw_Vault\logs\tasks\WinClaw-DailyHealth.log" 2>&1
"C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe" "C:\WinClaw_Vault\tools\full_selfcheck.py --quick" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-DailyHealth.log" 2>&1
echo [%date% %time%] Completed WinClaw-DailyHealth >> "C:\WinClaw_Vault\logs\tasks\WinClaw-DailyHealth.log" 2>&1
