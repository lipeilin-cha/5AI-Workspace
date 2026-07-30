@echo off
echo [%date% %time%] Starting WinClaw-EmergencyKill >> "C:\WinClaw_Vault\logs\tasks\WinClaw-EmergencyKill.log" 2>&1
python "C:\WinClaw_Vault\tools\emergency_kill.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-EmergencyKill.log" 2>&1
echo [%date% %time%] Completed WinClaw-EmergencyKill >> "C:\WinClaw_Vault\logs\tasks\WinClaw-EmergencyKill.log" 2>&1
