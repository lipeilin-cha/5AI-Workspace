@echo off
echo [%date% %time%] Starting WinClaw-Dream >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Dream.log" 2>&1
python "C:\WinClaw_Vault\tools\dream_processor.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Dream.log" 2>&1
echo [%date% %time%] Completed WinClaw-Dream >> "C:\WinClaw_Vault\logs\tasks\WinClaw-Dream.log" 2>&1
