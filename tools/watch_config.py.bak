#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Watch Config (配置看门狗) [FIXED]
功能：监控 openclaw.json 的哈希值，防止配置漂移。
修正点：
1. 初始化逻辑：如果哈希库为空或不存在，强制以当前配置为准建立基准。
2. 恢复逻辑：优先使用 .correct 备份，其次使用 .initial 备份。
"""

import hashlib
import json
import os
import sys
import shutil
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
CONFIG_PATH = os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json")
HASH_DB_PATH = os.path.join(WINCLAW_HOME, "cross_index", "config_hash.json")
BACKUP_DIR = os.path.join(WINCLAW_HOME, "backup_auto_fix")

def calculate_hash(file_path):
    sha256 = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except FileNotFoundError:
        return None

def load_expected_hash():
    try:
        with open(HASH_DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("expected_sha256")
    except (FileNotFoundError, json.JSONDecodeError):
        return None

def save_expected_hash(new_hash):
    os.makedirs(os.path.dirname(HASH_DB_PATH), exist_ok=True)
    data = {
        "expected_sha256": new_hash,
        "last_updated": datetime.now().isoformat()
    }
    with open(HASH_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def restore_from_backup():
    print("[WATCHDOG] Attempting to restore from backup...")
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    # 优先级1：使用明确的正确备份
    correct_backup = os.path.join(BACKUP_DIR, "openclaw.json.backup.correct")
    if os.path.exists(correct_backup):
        try:
            shutil.copy2(correct_backup, CONFIG_PATH)
            print(f"[WATCHDOG] Restored from correct backup.")
            return True
        except Exception as e:
            print(f"[WATCHDOG] Failed to restore from correct backup: {e}", file=sys.stderr)

    # 优先级2：使用初始备份
    initial_backup = os.path.join(BACKUP_DIR, "openclaw.json.backup.initial")
    if os.path.exists(initial_backup):
        try:
            shutil.copy2(initial_backup, CONFIG_PATH)
            print(f"[WATCHDOG] Restored from initial backup.")
            return True
        except Exception as e:
            print(f"[WATCHDOG] Failed to restore from initial backup: {e}", file=sys.stderr)
    
    return False

def main():
    if not os.path.exists(CONFIG_PATH):
        print("[WATCHDOG] CRITICAL: Config file not found!", file=sys.stderr)
        sys.exit(1)

    current_hash = calculate_hash(CONFIG_PATH)
    expected_hash = load_expected_hash()

    # --- 核心修正逻辑 ---
    # 情况1：哈希库不存在，或者里面的哈希值是空的（首次运行或数据库损坏）
    if expected_hash is None or expected_hash == "":
        print("[WATCHDOG] Initialization mode: Setting current config as golden master.")
        save_expected_hash(current_hash)
        sys.exit(0)

    # 情况2：验证模式
    if current_hash != expected_hash:
        print(f"[WATCHDOG] ALERT! Config drift detected!")
        print(f"[WATCHDOG] Expected: {expected_hash}")
        print(f"[WATCHDOG] Current:  {current_hash}")
        
        if restore_from_backup():
            print("[WATCHDOG] Auto-fix successful.")
            # 修复成功后，更新哈希数据库以匹配恢复的备份
            new_hash = calculate_hash(CONFIG_PATH)
            save_expected_hash(new_hash)
            sys.exit(0)
        else:
            print("[WATCHDOG] Auto-fix failed. Manual intervention required.", file=sys.stderr)
            sys.exit(2)
    
    # 情况3：一切正常
    sys.exit(0)

if __name__ == "__main__":
    main()
