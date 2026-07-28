#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Log Rotate (日志轮转)
功能：压缩旧日志，删除过旧日志，防止磁盘占满。
"""

import os
import sys
import gzip
import shutil
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_DIR = os.path.join(WINCLAW_HOME, "logs")

# 配置
MAX_AGE_DAYS = 30      # 日志最多保留30天
COMPRESS_AFTER_DAYS = 7 # 7天后压缩
SCAN_INTERVAL_HOURS = 24

def rotate_logs():
    """执行日志轮转"""
    if not os.path.exists(LOG_DIR):
        print(f"[LOGROTATE] Log directory not found: {LOG_DIR}")
        return

    now = datetime.now()
    print(f"[LOGROTATE] Starting scan at {now.isoformat()}")
    
    for filename in os.listdir(LOG_DIR):
        filepath = os.path.join(LOG_DIR, filename)
        
        # 跳过目录和非文件
        if not os.path.isfile(filepath):
            continue
            
        # 获取文件修改时间
        mod_time = datetime.fromtimestamp(os.path.getmtime(filepath))
        age = now - mod_time
        
        # 1. 删除过旧的日志
        if age > timedelta(days=MAX_AGE_DAYS):
            try:
                os.remove(filepath)
                print(f"[LOGROTATE] Deleted old log: {filename} (Age: {age.days}d)")
            except Exception as e:
                print(f"[LOGROTATE] Error deleting {filename}: {e}", file=sys.stderr)
            continue
            
        # 2. 压缩较旧的日志（且尚未压缩）
        if age > timedelta(days=COMPRESS_AFTER_DAYS) and not filename.endswith(".gz"):
            gz_path = filepath + ".gz"
            try:
                with open(filepath, 'rb') as f_in:
                    with gzip.open(gz_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                os.remove(filepath)
                print(f"[LOGROTATE] Compressed log: {filename} -> {filename}.gz")
            except Exception as e:
                print(f"[LOGROTATE] Error compressing {filename}: {e}", file=sys.stderr)

if __name__ == "__main__":
    rotate_logs()
    print("[LOGROTATE] Scan complete.")
