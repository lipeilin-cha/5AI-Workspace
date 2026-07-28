#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Fix Correct (自动修复)
功能：根据审计报告自动修复可修复项。
"""
import os, sys, json

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
AUDIT_REPORT = os.path.join(VAULT, "logs", "audit_report.json")

def fix_missing_dirs():
    dirs = ["tools", "logs", "cross_index", "backup_auto_fix", "_approved", "_staging"]
    for d in dirs:
        path = os.path.join(VAULT, d)
        if not os.path.exists(path):
            os.makedirs(path)
            print(f"[FIX] Created missing directory: {d}")

def main():
    if not os.path.exists(AUDIT_REPORT):
        print("[FIX] No audit report found. Run full_audit.py first.")
        return
    
    with open(AUDIT_REPORT, "r", encoding="utf-8") as f:
        report = json.load(f)
    
    print("[FIX] Analyzing audit report...")
    fixes = 0
    for r in report.get("results", []):
        if r["status"] == "FAIL":
            if r["name"] == "Dir_Tools":
                fix_missing_dirs()
                fixes += 1
            # 可扩展其他修复逻辑
    
    print(f"[FIX] Applied {fixes} fixes.")

if __name__ == "__main__":
    main()
