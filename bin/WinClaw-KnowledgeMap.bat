@echo off
echo [%date% %time%] Starting WinClaw-KnowledgeMap >> "C:\WinClaw_Vault\logs\tasks\WinClaw-KnowledgeMap.log" 2>&1
python "C:\WinClaw_Vault\tools\knowledge_map.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-KnowledgeMap.log" 2>&1
echo [%date% %time%] Completed WinClaw-KnowledgeMap >> "C:\WinClaw_Vault\logs\tasks\WinClaw-KnowledgeMap.log" 2>&1
