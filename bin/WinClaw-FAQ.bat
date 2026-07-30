@echo off
echo [%date% %time%] Starting WinClaw-FAQ >> "C:\WinClaw_Vault\logs\tasks\WinClaw-FAQ.log" 2>&1
python "C:\WinClaw_Vault\tools\faq_incubator.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-FAQ.log" 2>&1
echo [%date% %time%] Completed WinClaw-FAQ >> "C:\WinClaw_Vault\logs\tasks\WinClaw-FAQ.log" 2>&1
