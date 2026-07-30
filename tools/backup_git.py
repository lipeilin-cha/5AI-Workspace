#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
backup_git.py - Git 每日备份

功能：
1. 自动 add 所有变更
2. 自动 commit（含日期标记）
3. 自动 push 到远程（如已配置）

用法：
    python backup_git.py              # 执行备份
    python backup_git.py --no-push    # 仅 commit，不 push

路径：
    工作区: C:\WinClaw_Vault
"""

import os
import sys
import subprocess
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

def run_git(cmd, check=True):
    """执行 Git 命令"""
    full_cmd = ["git", "-C", WINCLAW_HOME] + cmd
    result = subprocess.run(full_cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"[ERROR] {result.stderr}")
    return result

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Git 每日备份")
    parser.add_argument("--no-push", action="store_true", help="不推送远程")
    args = parser.parse_args()

    # 检查是否在 Git 仓库中
    result = run_git(["status", "--porcelain"], check=False)
    if "fatal" in result.stderr:
        print("[ERROR] 不在 Git 仓库中")
        sys.exit(1)

    # 检查是否有变更
    if not result.stdout.strip():
        print("[INFO] 无变更需要备份")
        return

    # Add 所有变更
    print("[INFO] 添加所有变更...")
    run_git(["add", "-A"])

    # Commit
    date_str = datetime.now().strftime("%Y-%m-%d")
    message = f"Daily backup {date_str}"
    print(f"[INFO] 提交: {message}")
    run_git(["commit", "-m", message])

    # Push
    if not args.no_push:
        print("[INFO] 推送到远程...")
        result = run_git(["push"], check=False)
        if result.returncode != 0:
            print(f"[WARN] 推送失败: {result.stderr}")

    print("[OK] 备份完成")

if __name__ == "__main__":
    main()