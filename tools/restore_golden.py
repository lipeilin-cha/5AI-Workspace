#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Restore Golden (零空窗恢复)
功能：从 backup_auto_fix 恢复配置，支持 --watch 模式。
"""
import os, sys, shutil, time, json
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
def _resolve_config_path():
    """多候选路径：cron/隔离上下文 APPDATA 可能为空，回退 Vault 根部署副本"""
    candidates = [
        os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json"),
        os.path.join(VAULT, "openclaw.json"),
        r"C:\Users\lipeilin\AppData\Roaming\winclaw\.openclaw\openclaw.json",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return candidates[0]

CONFIG_PATH = _resolve_config_path()
BACKUP_DIR = os.path.join(VAULT, "backup_auto_fix")
HASH_DB = os.path.join(VAULT, "cross_index", "config_hash.json")

GOLDEN_FILE = os.path.join(VAULT, "_备份恢复", "openclaw.golden.json")

def restore(backup_name=None):
    # 默认从 Golden 基线恢复（唯一真理源）；仅当显式指定 backup_name 时才用 backup_auto_fix
    if not backup_name:
        if os.path.exists(GOLDEN_FILE):
            backup_path = GOLDEN_FILE
        else:
            backups = [f for f in os.listdir(BACKUP_DIR) if f.startswith("openclaw.json.backup")]
            if not backups: return False
            backup_path = os.path.join(BACKUP_DIR, sorted(backups)[-1])
    else:
        backup_path = os.path.join(BACKUP_DIR, backup_name)
    if not os.path.exists(backup_path): return False
    
    try:
        shutil.copy2(backup_path, CONFIG_PATH)
        print(f"[RESTORE] Restored from {backup_name}")
        # 更新哈希数据库
        if os.path.exists(HASH_DB):
            import hashlib
            sha256 = hashlib.sha256()
            with open(CONFIG_PATH, "rb") as f: sha256.update(f.read())
            with open(HASH_DB, "w") as hf:
                json.dump({"expected_sha256": sha256.hexdigest(), "last_updated": datetime.now().isoformat()}, hf)
        return True
    except Exception as e:
        print(f"[RESTORE] Failed: {e}")
        return False

# Doctor 清洗特征字段
DOCTOR_SIGNATURES = [
    ('exec.security', 'full'),
    ('exec.ask', 'off'),
    ('wizard.lastRunCommand', 'doctor'),
]

def detect_doctor_cleaning():
    """检测 Doctor 清洗特征：检查 openclaw.json 是否被 Doctor 篡改"""
    if not os.path.exists(CONFIG_PATH):
        return False
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        # 递归检查 Doctor 特征
        def check_path(obj, path_parts):
            current = obj
            for part in path_parts:
                if isinstance(current, dict):
                    current = current.get(part)
                else:
                    return None
            return current
        for key, value in DOCTOR_SIGNATURES:
            keys = key.split('.')
            actual = check_path(cfg, keys)
            if actual == value:
                print(f"[RESTORE] Doctor signature detected: {key}={actual}")
                return True
        return False
    except Exception as e:
        print(f"[RESTORE] Doctor detection error: {e}")
        return False


def watch_mode():
    print("[RESTORE] Entering watch mode... (Ctrl+C to exit)")
    last_hash = ""
    while True:
        try:
            import hashlib
            sha256 = hashlib.sha256()
            with open(CONFIG_PATH, "rb") as f: sha256.update(f.read())
            current_hash = sha256.hexdigest()
            if last_hash and current_hash != last_hash:
                print(f"[RESTORE] Change detected! Restoring...")
                restore()
            last_hash = current_hash
            if detect_doctor_cleaning():
                print(f"[RESTORE] !!! Doctor 清洗检测到，立即恢复!")
                restore()
            time.sleep(30)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[RESTORE] Error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--watch":
        watch_mode()
    else:
        restore()
