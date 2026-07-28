#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Memory Compress (记忆压缩)
功能：压缩 HEARTBEAT.md, MEMORY.md 等历史记录，防止无限膨胀。
"""
import os, sys, re
from datetime import datetime, timedelta

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
FILES_TO_COMPRESS = ["HEARTBEAT.md", "MEMORY.md", "logs/heartbeat.log"]

def compress_file(path, days=30):
    if not os.path.exists(path): return
    cutoff = datetime.now() - timedelta(days=days)
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    compressed = 0
    for line in lines:
        # 简单规则：删除超过N天的日志行（以时间戳开头）
        match = re.match(r"\[(\d{4}-\d{2}-\d{2})", line)
        if match:
            log_date = datetime.strptime(match.group(1), "%Y-%m-%d")
            if log_date < cutoff:
                compressed += 1
                continue
        new_lines.append(line)
    
    if compressed > 0:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        print(f"[COMPRESS] {path}: removed {compressed} old entries.")

if __name__ == "__main__":
    print("[COMPRESS] Starting memory compression...")
    for f in FILES_TO_COMPRESS:
        full_path = os.path.join(VAULT, f)
        compress_file(full_path)
    print("[COMPRESS] Compression finished.")
