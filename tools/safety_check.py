#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Safety Check (沙箱围栏) [v2.0]
功能：强制执行文件系统保护，禁止对核心目录/文件的非法写入
保护范围：_governance/ tools/ cross_index/ backup_auto_fix/ _archive/ SOUL.md
"""

import sys, os, argparse
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

# 受保护目录（红线物理体现）
PROTECTED_DIRS = [
    os.path.join(WINCLAW_HOME, "_governance"),
    os.path.join(WINCLAW_HOME, "tools"),
    os.path.join(WINCLAW_HOME, "cross_index"),
    os.path.join(WINCLAW_HOME, "backup_auto_fix"),
    os.path.join(WINCLAW_HOME, "_archive"),           # §5.3.4-2
    os.path.join(WINCLAW_HOME, "_备份恢复"),
    os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw"),
]

# 受保护文件（§5.3.4-3）
PROTECTED_FILES = [
    os.path.join(WINCLAW_HOME, "SOUL.md"),              # §5.3.4-3
    os.path.join(WINCLAW_HOME, "AGENTS.md"),
    os.path.join(WINCLAW_HOME, "IDENTITY.md"),
    os.path.join(WINCLAW_HOME, "MEMORY.md"),
]

def normalize_path(path):
    return os.path.normcase(os.path.abspath(path))

def is_protected(path):
    """检查路径是否受保护"""
    norm = normalize_path(path)
    for d in PROTECTED_DIRS:
        if norm.startswith(normalize_path(d)):
            return True
    for f in PROTECTED_FILES:
        if norm == normalize_path(f):
            return True
    return False

def log_violation(op, target):
    log_dir = os.path.join(WINCLAW_HOME, "logs")
    os.makedirs(log_dir, exist_ok=True)
    with open(os.path.join(log_dir, "safety_violations.log"), "a", encoding="utf-8") as fh:
        fh.write(f"[{datetime.now().isoformat()}] BLOCKED op={op} target={target}\n")

def main():
    parser = argparse.ArgumentParser(description="WinClaw Safety Check")
    parser.add_argument("operation", help="Operation type (write, delete)")
    parser.add_argument("target_path", help="Target file or directory path")
    args = parser.parse_args()

    target = args.target_path
    check_path = target
    if not os.path.exists(check_path):
        check_path = os.path.dirname(target)
        while check_path and not os.path.exists(check_path):
            check_path = os.path.dirname(check_path)

    if check_path and is_protected(check_path):
        log_violation(args.operation, target)
        print(f"[SAFETY_CHECK] BLOCKED: op={args.operation} target={target}", file=sys.stderr)
        sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    main()
