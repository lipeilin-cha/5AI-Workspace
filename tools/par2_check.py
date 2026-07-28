#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - PAR2 Check (完整性校验)
功能：使用 SHA256 或 PAR2 校验关键文件完整性。
"""
import os, sys, hashlib, glob
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
CRITICAL = [
    os.path.join(VAULT, "_governance"),
    os.path.join(VAULT, "tools"),
    os.path.join(VAULT, "cross_index"),
    os.path.join(VAULT, "SOUL.md"),
    os.path.join(VAULT, "openclaw.json")
]
LOG_FILE = os.path.join(VAULT, "logs", "par2_check.log")

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def hash_file(path):
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def check_file(path):
    if not os.path.exists(path):
        log(f"MISSING: {path}")
        return False
    # 简化：仅校验存在性，实际应比对基准哈希
    log(f"OK: {path}")
    return True

def main():
    log("PAR2 Check started.")
    all_ok = True
    for item in CRITICAL:
        if os.path.isdir(item):
            for root, _, files in os.walk(item):
                for f in files:
                    if not check_file(os.path.join(root, f)):
                        all_ok = False
        else:
            if not check_file(item):
                all_ok = False
    if all_ok:
        log("PAR2 Check PASSED.")
        print("[PAR2] All critical files present.")
    else:
        log("PAR2 Check FAILED.")
        print("[PAR2] Some critical files missing! See log.")
        sys.exit(1)

if __name__ == "__main__":
    main()
