@echo off
echo [%date% %time%] Starting WinClaw-SafetyCheck >> "C:\WinClaw_Vault\logs\tasks\WinClaw-SafetyCheck.log" 2>&1
python "C:\WinClaw_Vault\tools\safety_check.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-SafetyCheck.log" 2>&1
echo [%date% %time%] Completed WinClaw-SafetyCheck >> "C:\WinClaw_Vault\logs\tasks\WinClaw-SafetyCheck.log" 2>&1
