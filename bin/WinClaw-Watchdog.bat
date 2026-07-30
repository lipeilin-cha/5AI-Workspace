@echo off
echo [%date% %time%] Starting WinClaw-Watchdog >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Watchdog.log" 2>&1
"C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe" "C:\WinClaw_Vault\tools\restore_golden.py --watch" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Watchdog.log" 2>&1
echo [%date% %time%] Completed WinClaw-Watchdog >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Watchdog.log" 2>&1
