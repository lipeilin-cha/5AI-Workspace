@echo off
echo [%date% %time%] Starting WinClaw-OrphanTracker >> "C:\WinClaw_Vault\logs\tasks\WinClaw-OrphanTracker.log" 2>&1
python "C:\WinClaw_Vault\tools\orphan_node_tracker.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-OrphanTracker.log" 2>&1
echo [%date% %time%] Completed WinClaw-OrphanTracker >> "C:\WinClaw_Vault\logs\tasks\WinClaw-OrphanTracker.log" 2>&1
