#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw Post-Commit Hook (Final Fix)
功能：提交后自动更新 cross_indexindexndex.json (§3.6.1-1)
"""

import os, sys, subprocess, datetime, json

VAULT = "C:\\WinClaw_Vault"
LOG_FILE = os.path.join(VAULT, "logs", "post_commit.log")
PYTHON_EXE = "C:\\Users\\lipeilin\\AppData\\Local\\Programs\\Python\\Python312\\python.exe"
REBUILD_SCRIPT = os.path.join(VAULT, "tools", "rebuild_cross_index.py")
INDEX_FILE = os.path.join(VAULT, "cross_index", "index.json")

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.datetime.now().isoformat()}] {msg}\n")

def main():
    log("Post-commit hook triggered")
    try:
        # 直接调用 rebuild_cross_index.py（无参数，默认增量模式）
        result = subprocess.run(
            [PYTHON_EXE, REBUILD_SCRIPT],
            capture_output=True, text=True, timeout=60
        )
        
        if result.returncode != 0:
            log(f"ERROR: rebuild failed: {result.stderr.strip()}")
            return 1
        
        # 验证索引文件是否被更新（关键修正：检查 index.json 而非 _INDEX.md）
        if not os.path.exists(INDEX_FILE):
            log("ERROR: index.json not found after rebuild")
            return 1
        
        # 检查文件修改时间是否为今天
        mtime = os.path.getmtime(INDEX_FILE)
        mtime_dt = datetime.datetime.fromtimestamp(mtime)
        if mtime_dt.date() != datetime.date.today():
            log(f"WARN: index.json not updated today (mtime: {mtime_dt})")
            # 不算致命错误，但记录警告
        
        # 验证 JSON 有效性
        try:
            with open(INDEX_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                entry_count = len(data)
                log(f"SUCCESS: Index rebuilt with {entry_count} entries. File updated at {mtime_dt.isoformat()}")
                return 0
        except json.JSONDecodeError as e:
            log(f"ERROR: index.json corrupted: {e}")
            return 1
            
    except subprocess.TimeoutExpired:
        log("ERROR: rebuild timed out")
        return 1
    except Exception as e:
        log(f"ERROR: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())


