@echo off
echo [%date% %time%] Starting WinClaw-MemoryCompress >> "C:\WinClaw_Vault\logs\tasks\WinClaw-MemoryCompress.log" 2>&1
python "C:\WinClaw_Vault\tools\memory_compress.py"  >> "C:\WinClaw_Vault\logs\tasks\WinClaw-MemoryCompress.log" 2>&1
echo [%date% %time%] Completed WinClaw-MemoryCompress >> "C:\WinClaw_Vault\logs\tasks\WinClaw-MemoryCompress.log" 2>&1
