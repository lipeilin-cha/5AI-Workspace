#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Trigger Evolution (知识收割)
功能：扫描 _approved 目录新增文件，触发索引更新与知识演化。
"""
import os, sys, json, hashlib, shutil
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED = os.path.join(VAULT, "_approved")
STAGING = os.path.join(VAULT, "_staging")
LOG_DIR = os.path.join(VAULT, "logs")
EVOLUTION_LOG = os.path.join(LOG_DIR, "evolution.log")

def log(msg):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(EVOLUTION_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def scan_new_files():
    # 简化版：扫描 _approved 下新增文件，实际应结合 git status 或索引时间戳
    # 这里仅做演示：移动 _staging 中已审核文件到 _approved
    if not os.path.exists(STAGING): return []
    moved = []
    for root, _, files in os.walk(STAGING):
        for f in files:
            if f.endswith(".md") or f.endswith(".txt"):
                src = os.path.join(root, f)
                dst = os.path.join(APPROVED, f)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.move(src, dst)
                moved.append(dst)
                log(f"Moved {src} -> {dst}")
    return moved

def trigger_index_rebuild():
    # 调用 rebuild_cross_index.py（如果存在）
    rebuilder = os.path.join(VAULT, "tools", "rebuild_cross_index.py")
    if os.path.exists(rebuilder):
        log("Triggering index rebuild...")
        os.system(f'python "{rebuilder}" --full-rebuild')

if __name__ == "__main__":
    log("Evolution harvest started.")
    new_files = scan_new_files()
    if new_files:
        log(f"Found {len(new_files)} new files.")
        trigger_index_rebuild()
    else:
        log("No new files found.")
    log("Evolution harvest finished.")
