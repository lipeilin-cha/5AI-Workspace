@echo off
echo [%date% %time%] Starting WinClaw-KnowledgeHealth >> "C:\WinClaw_Vault\logs\tasks\WinClaw-KnowledgeHealth.log" 2>&1
python "C:\WinClaw_Vault\tools\knowledge_health_check.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-KnowledgeHealth.log" 2>&1
echo [%date% %time%] Completed WinClaw-KnowledgeHealth >> "C:\WinClaw_Vault\logs\tasks\WinClaw-KnowledgeHealth.log" 2>&1
