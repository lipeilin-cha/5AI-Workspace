@echo off
echo [%date% %time%] Starting WinClaw-HybridSearch >> "C:\WinClaw_Vault\logs\tasks\WinClaw-HybridSearch.log" 2>&1
python "C:\WinClaw_Vault\tools\hybrid_search.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-HybridSearch.log" 2>&1
echo [%date% %time%] Completed WinClaw-HybridSearch >> "C:\WinClaw_Vault\logs\tasks\WinClaw-HybridSearch.log" 2>&1
