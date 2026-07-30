@echo off
echo [%date% %time%] Starting Harvest >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Harvest.log" 2>&1
python "C:\WinClaw_Vault\tools\trigger_evolution.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Harvest.log" 2>&1
echo [%date% %time%] Completed Harvest >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Harvest.log" 2>&1
