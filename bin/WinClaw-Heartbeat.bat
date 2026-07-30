@echo off
echo [%date% %time%] Starting Heartbeat >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Heartbeat.log" 2>&1
python "C:\WinClaw_Vault\tools\health_probe.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Heartbeat.log" 2>&1
echo [%date% %time%] Completed Heartbeat >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Heartbeat.log" 2>&1
