@echo off
echo [%date% %time%] Starting WinClaw-IsolationCheck >> "C:\WinClaw_Vault\logs\tasks\WinClaw-IsolationCheck.log" 2>&1
python "C:\WinClaw_Vault\tools\isolation_check.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-IsolationCheck.log" 2>&1
echo [%date% %time%] Completed WinClaw-IsolationCheck >> "C:\WinClaw_Vault\logs\tasks\WinClaw-IsolationCheck.log" 2>&1
