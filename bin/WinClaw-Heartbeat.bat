@echo off
echo [%date% %time%] Starting WinClaw-Heartbeat >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Heartbeat.log" 2>&1
"C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe" "C:\WinClaw_Vault\tools\health_probe.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Heartbeat.log" 2>&1
echo [%date% %time%] Completed WinClaw-Heartbeat >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Heartbeat.log" 2>&1
