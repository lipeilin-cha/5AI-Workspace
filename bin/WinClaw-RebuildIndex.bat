@echo off
echo [%date% %time%] Starting WinClaw-RebuildIndex >> "C:\WinClaw_Vault\logs\tasks\WinClaw-RebuildIndex.log" 2>&1
python "C:\WinClaw_Vault\tools\rebuild_cross_index.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-RebuildIndex.log" 2>&1
echo [%date% %time%] Completed WinClaw-RebuildIndex >> "C:\WinClaw_Vault\logs\tasks\WinClaw-RebuildIndex.log" 2>&1
