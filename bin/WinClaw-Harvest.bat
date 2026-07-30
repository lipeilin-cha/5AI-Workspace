@echo off
echo [%date% %time%] Starting WinClaw-Harvest >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Harvest.log" 2>&1
"C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe" "C:\WinClaw_Vault\tools\trigger_evolution.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Harvest.log" 2>&1
echo [%date% %time%] Completed WinClaw-Harvest >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Harvest.log" 2>&1
