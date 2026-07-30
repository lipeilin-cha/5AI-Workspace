@echo off
echo [%date% %time%] Starting WinClaw-HumanCommitRatio >> "C:\WinClaw_Vault\logs\tasks\WinClaw-HumanCommitRatio.log" 2>&1
python "C:\WinClaw_Vault\tools\human_commit_ratio.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-HumanCommitRatio.log" 2>&1
echo [%date% %time%] Completed WinClaw-HumanCommitRatio >> "C:\WinClaw_Vault\logs\tasks\WinClaw-HumanCommitRatio.log" 2>&1
