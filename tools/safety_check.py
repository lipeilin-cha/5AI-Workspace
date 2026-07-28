#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Safety Check (沙箱围栏)
功能：强制执行文件系统保护，禁止对核心目录的非法写入。
"""

import sys
import os
import argparse

# 受保护的神圣目录（五条红线物理体现）
# 必须使用 WINCLAW_HOME 环境变量，确保路径正确
WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

PROTECTED_DIRS = [
    os.path.join(WINCLAW_HOME, "_governance"),
    os.path.join(WINCLAW_HOME, "tools"),
    os.path.join(WINCLAW_HOME, "cross_index"),
    os.path.join(WINCLAW_HOME, "backup_auto_fix"),
    os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw"),
]

def normalize_path(path):
    """标准化路径，去除盘符大小写差异和斜杠差异"""
    return os.path.normcase(os.path.abspath(path))

def is_protected(path):
    """检查路径是否位于受保护目录内"""
    norm_path = normalize_path(path)
    for protected in PROTECTED_DIRS:
        if norm_path.startswith(normalize_path(protected)):
            return True
    return False

def main():
    parser = argparse.ArgumentParser(description="WinClaw Safety Check")
    parser.add_argument("operation", help="Operation type (e.g., write, delete)")
    parser.add_argument("target_path", help="Target file or directory path")
    args = parser.parse_args()

    target = args.target_path

    # 检查路径是否存在，如果不存在，检查其父目录（针对新建文件的情况）
    check_path = target
    if not os.path.exists(check_path):
        check_path = os.path.dirname(target)
        # 如果父目录也不存在，逐级向上找
        while check_path and not os.path.exists(check_path):
            check_path = os.path.dirname(check_path)

    if check_path and is_protected(check_path):
        # 拦截操作并记录
        log_violation(args.operation, target)
        print(f"[SAFETY_CHECK] BLOCKED: Operation '{args.operation}' on protected path: {target}", file=sys.stderr)
        sys.exit(1)  # 返回非零退出码，告知调用者操作被拒绝
    
    # 路径安全，允许通行
    sys.exit(0)

def log_violation(op, path):
    """记录违规尝试"""
    log_dir = os.path.join(WINCLAW_HOME, "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "safety_violations.log")
    from datetime import datetime
    timestamp = datetime.now().isoformat()
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] BLOCKED op={op} path={path}\n")

if __name__ == "__main__":
    main()
