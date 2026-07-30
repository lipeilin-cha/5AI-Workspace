@echo off
echo [%date% %time%] Starting Canary >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Canary.log" 2>&1
python "C:\WinClaw_Vault\tools\canary_scorer.py" >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Canary.log" 2>&1
echo [%date% %time%] Completed Canary >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Canary.log" 2>&1
