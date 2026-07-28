#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Check Environment (环境检查)
功能：验证 Python、PATH、依赖等。
"""
import os, sys, subprocess

def check_cmd(cmd):
    try:
        subprocess.run([cmd, "--version"], capture_output=True, check=True)
        print(f"[ENV] {cmd}: OK")
        return True
    except:
        print(f"[ENV] {cmd}: MISSING")
        return False

if __name__ == "__main__":
    print("[ENV] Checking environment...")
    checks = [
        ("python", sys.version_info >= (3, 10)),
        ("git", check_cmd("git")),
        ("WINCLAW_HOME", bool(os.environ.get("WINCLAW_HOME"))),
        ("PATH_tools", "tools" in os.environ.get("PATH", "").replace("\\\\", "\\"))
    ]
    for name, ok in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[ENV] {name}: {status}")
    sys.exit(0 if all(ok for _, ok in checks) else 1)
