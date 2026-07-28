#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Injection Scanner (注入扫描)
功能：扫描 _staging/raw_inbox 的危险内容并隔离。
"""
import os, sys, shutil
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
STAGING = os.path.join(VAULT, "_staging")
RAW_INBOX = os.path.join(VAULT, "raw_inbox")
QUARANTINE = os.path.join(VAULT, "_archive", "quarantine")
DANGEROUS = ["<script>", "eval(", "rm -rf", "DELETE FROM"]

def scan_dir(path):
    if not os.path.exists(path): return
    for root, _, files in os.walk(path):
        for f in files:
            full = os.path.join(root, f)
            with open(full, "r", encoding="utf-8", errors="ignore") as fp:
                content = fp.read()
                for danger in DANGEROUS:
                    if danger in content:
                        print(f"[SCANNER] Dangerous pattern '{danger}' found in {full}")
                        # 移动到隔离区
                        os.makedirs(QUARANTINE, exist_ok=True)
                        shutil.move(full, os.path.join(QUARANTINE, f"{datetime.now().timestamp()}_{f}"))
                        print(f"[SCANNER] File quarantined.")

if __name__ == "__main__":
    print("[SCANNER] Starting injection scan...")
    scan_dir(STAGING)
    scan_dir(RAW_INBOX)
    print("[SCANNER] Scan completed.")
