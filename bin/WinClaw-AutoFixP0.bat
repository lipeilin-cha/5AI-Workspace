@echo off
echo [%date% %time%] Starting WinClaw-AutoFixP0 >> "C:\WinClaw_Vault\logs\tasks\WinClaw-AutoFixP0.log" 2>&1
python "C:\WinClaw_Vault\tools\auto_fix_p0.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-AutoFixP0.log" 2>&1
echo [%date% %time%] Completed WinClaw-AutoFixP0 >> "C:\WinClaw_Vault\logs\tasks\WinClaw-AutoFixP0.log" 2>&1
