@echo off
echo [%date% %time%] Starting Watchdog >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Watchdog.log" 2>&1
python "C:\WinClaw_Vault\tools\restore_golden.py --watch" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Watchdog.log" 2>&1
echo [%date% %time%] Completed Watchdog >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Watchdog.log" 2>&1
