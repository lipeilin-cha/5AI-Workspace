#!/usr/bin/env python3
"""WinClaw v1.5 - Restore All (灾难恢复)
功能：L4 级别完整系统恢复
"""

import os, sys, shutil, json, subprocess, hashlib
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "restore_all.log")
BACKUP_DIR = os.path.join(WINCLAW_HOME, "_备份恢复")
GOLDEN_CONFIG = os.path.join(BACKUP_DIR, "openclaw.golden.json")
CONFIG_PATH = os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json")

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def verify_file(path):
    return os.path.exists(path) and os.path.getsize(path) > 0

def step(num, desc):
    print(f"\n[Step {num}] {desc}")

def restore_config():
    """从黄金备份恢复配置"""
    step(1, "恢复 openclaw.json")
    if not verify_file(GOLDEN_CONFIG):
        print("  ❌ 黄金备份不存在")
        return False
    try:
        dest_dir = os.path.dirname(CONFIG_PATH)
        os.makedirs(dest_dir, exist_ok=True)
        shutil.copy2(GOLDEN_CONFIG, CONFIG_PATH)
        print(f"  ✅ 配置已恢复: {CONFIG_PATH}")
        log("Config restored from golden")
        return True
    except Exception as e:
        print(f"  ❌ 恢复失败: {e}")
        return False

def restore_core_files():
    """从 Git 恢复核心文件"""
    step(2, "恢复核心文件")
    core = ["SOUL.md", "AGENTS.md", "IDENTITY.md", "MEMORY.md", "TOOLS.md"]
    restored = 0
    for f in core:
        try:
            subprocess.run(["git", "-C", WINCLAW_HOME, "checkout", "--", f],
                           capture_output=True, timeout=10)
            print(f"  ✅ {f}")
            restored += 1
        except:
            print(f"  ❌ {f} 恢复失败")
    log(f"Core files restored: {restored}/{len(core)}")
    return restored > 0

def verify_integrity():
    """验证恢复后完整性"""
    step(3, "验证完整性")
    integrity = os.path.join(WINCLAW_HOME, "tools", "integrity_check.py")
    if os.path.exists(integrity):
        result = subprocess.run([sys.executable, integrity], capture_output=True, text=True, timeout=30)
        print(result.stdout)
        return result.returncode == 0
    return True

def main():
    print("=" * 50)
    print("  WinClaw 灾难恢复 (L4)")
    print(f"  {datetime.now().isoformat()}")
    print("=" * 50)

    phases = [restore_config, restore_core_files, verify_integrity]
    success = True
    for phase in phases:
        if not phase():
            success = False
            break

    print("\n" + "=" * 50)
    if success:
        print("  🟢 恢复完成: 系统已恢复至稳定状态")
    else:
        print("  🔴 恢复部分失败: 请检查日志")
    print("=" * 50)
    log("Restore all completed" if success else "Restore all FAILED")

if __name__ == "__main__":
    main()
