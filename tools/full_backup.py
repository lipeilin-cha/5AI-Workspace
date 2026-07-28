#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Full Backup (Git 备份) [Encoding Fixed]
功能：提交所有变更，打标签，推送远程。
修正：强制使用 UTF-8 编码，解决 Windows 中文环境解码错误。
"""
import os
import sys
import subprocess
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
os.chdir(VAULT)

def run(cmd):
    """执行命令并强制使用 UTF-8 解码输出"""
    print(f"[BACKUP] Executing: {cmd}")
    # 关键修正：指定 encoding='utf-8'，并设置 errors='ignore' 或 'replace' 防止个别字符导致崩溃
    # 使用 text=True (等价于 universal_newlines=True) 让 stdout/stderr 返回字符串
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='ignore'  # 遇到无法解码的字符直接忽略，保证流程不中断
    )
    if result.returncode != 0:
        # 打印 stderr 时注意，它已经是字符串了
        print(f"[BACKUP] ERROR: {result.stderr}")
        # 如果是初次运行，git status 可能会有一些提示，不一定是致命错误，我们不急着 exit
        # 但为了安全，如果是 git add 或 commit 失败，我们再退出
        if "add" in cmd or "commit" in cmd:
            sys.exit(1)
    # 打印 stdout（如果有）
    if result.stdout:
        print(f"[BACKUP] Output: {result.stdout.strip()}")
    return result.stdout

if __name__ == "__main__":
    print("[BACKUP] Starting Git backup...")
    
    # 确保 logs 目录存在（防止之前报错）
    os.makedirs("logs", exist_ok=True)
    
    # 确保是 git 仓库
    if not os.path.exists(".git"):
        print("[BACKUP] Not a git repo. Initializing...")
        run("git init")
        run('git config user.name "WinClaw AI"')
        run('git config user.email "ai@winclaw.local"')
        # 建议：设置仓库默认分支为 main（现代标准）
        run("git branch -M main")
    
    # 添加所有文件
    run("git add -A")
    
    # 提交（如果无变更则跳过）
    status = run("git status --porcelain")
    if status.strip():
        msg = f"Automated backup {datetime.now().isoformat()}"
        run(f'git commit -m "{msg}"')
        
        # 打标签
        tag = f"backup-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        run(f"git tag {tag}")
        print(f"[BACKUP] Created tag: {tag}")
        
        # 推送（如果有远程）
        try:
            run("git push origin --tags")
            run("git push origin main")
        except Exception as e:
            print(f"[BACKUP] Note: Push failed or no remote configured. {e}")
            print("[BACKUP] Local backup completed successfully.")
    else:
        print("[BACKUP] No changes to commit.")
    
    print("[BACKUP] Backup completed.")