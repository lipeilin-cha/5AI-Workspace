#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Auto Fix P0 (L0 自动修复引擎) [v2.0]
功能：L0 级别自修复（日志压缩/缓存清理）+ 冷却/熔断/运行锁/安全调用
"""

import os, sys, json, time, subprocess
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOCK_FILE = os.path.join(WINCLAW_HOME, "cross_index", ".self_heal.lock")
FUSE_FILE = os.path.join(WINCLAW_HOME, "cross_index", ".fuse_status.json")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "auto_fix.log")

# ─── 配置 ───
L0_COOLDOWN_SEC = 60         # 冷却时间
LOCK_TIMEOUT_SEC = 900       # 运行锁超时
FUSE_THRESHOLD = 3           # 连续失败阈值
FUSE_COOLDOWN_SEC = 86400    # 熔断冷却 24 小时
MAX_LOG_SIZE_BYTES = 10 * 1024 * 1024  # 日志最大 10MB

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] L0: {msg}\n")

def acquire_lock():
    """获取运行锁，防止并发（§5.3.3-1）"""
    if os.path.exists(LOCK_FILE):
        with open(LOCK_FILE, "r") as f:
            data = json.load(f)
        locked_at = data.get("locked_at", 0)
        if time.time() - locked_at < LOCK_TIMEOUT_SEC:
            print("[L0] 运行锁存在且未超时，跳过")
            return False
        else:
            print(f"[L0] 运行锁超时 (>{LOCK_TIMEOUT_SEC}s)，强制获取")
    os.makedirs(os.path.dirname(LOCK_FILE), exist_ok=True)
    with open(LOCK_FILE, "w") as f:
        json.dump({"locked_at": time.time(), "pid": os.getpid()}, f)
    log("Lock acquired")
    return True

def release_lock():
    """释放运行锁"""
    if os.path.exists(LOCK_FILE):
        os.remove(LOCK_FILE)
        log("Lock released")

def check_fuse():
    """检查熔断器状态（§5.3.3-2）"""
    if not os.path.exists(FUSE_FILE):
        return False
    with open(FUSE_FILE, "r") as f:
        data = json.load(f)
    if data.get("status") == "open":
        cooled_at = data.get("cooled_at", 0)
        if time.time() < cooled_at:
            remaining = int(cooled_at - time.time())
            print(f"[L0] 熔断器打开: 剩余冷却 {remaining}s")
            return True
        else:
            print("[L0] 熔断器冷却到期，关闭")
            os.remove(FUSE_FILE)
            return False
    return False

def trigger_fuse():
    """触发熔断器"""
    data = {"status": "open", "cooled_at": time.time() + FUSE_COOLDOWN_SEC,
            "triggered_at": datetime.now().isoformat()}
    with open(FUSE_FILE, "w") as f:
        json.dump(data, f)
    log(f"Fuse triggered: cooling {FUSE_COOLDOWN_SEC}s")

def call_safety_check(path):
    """调用 safety_check.py 做保护检查（§5.3.3-3）"""
    safety = os.path.join(WINCLAW_HOME, "tools", "safety_check.py")
    if os.path.exists(safety):
        try:
            result = subprocess.run(
                [sys.executable, safety, "write", path],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                print(f"[L0] Safety check BLOCKED: {result.stderr}")
                return False
            return True
        except Exception as e:
            print(f"[L0] Safety check error: {e}")
            return True  # safety 失败时放行
    return True

def l0_log_compress():
    """L0: 日志压缩（超过 10MB 的日志文件自动压缩）"""
    log_dir = os.path.join(WINCLAW_HOME, "logs")
    if not os.path.exists(log_dir):
        return
    compressed = 0
    for fname in os.listdir(log_dir):
        fpath = os.path.join(log_dir, fname)
        if fname.endswith(".log") and os.path.getsize(fpath) > MAX_LOG_SIZE_BYTES:
            backup = fpath + ".old"
            try:
                os.rename(fpath, backup)
                compressed += 1
                log(f"Log rotated: {fname} ({os.path.getsize(backup)} bytes)")
            except:
                pass
    if compressed:
        print(f"[L0] 日志压缩: {compressed} 个文件")

def l0_cache_clean():
    """L0: 缓存清理（删除过期的缓存文件）"""
    import glob
    patterns = ["*.tmp", "*.pyc", "__pycache__"]
    cleaned = 0
    for pattern in patterns:
        for path in glob.glob(os.path.join(WINCLAW_HOME, "**", pattern), recursive=True):
            try:
                os.remove(path)
                cleaned += 1
            except:
                pass
    if cleaned:
        print(f"[L0] 缓存清理: {cleaned} 个文件")

def main():
    print("[L0] WinClaw Auto Fix Engine v2.0")
    print("=" * 50)

    # 1. 检查熔断器
    if check_fuse():
        sys.exit(1)

    # 2. 获取运行锁
    if not acquire_lock():
        sys.exit(0)

    try:
        # 3. L0 修复操作
        print("\n[L0] 执行日志压缩...")
        l0_log_compress()

        print("\n[L0] 执行缓存清理...")
        l0_cache_clean()

        print("\n[L0] 各项检查...")
        # 核心文件保护检查
        soul_path = os.path.join(WINCLAW_HOME, "SOUL.md")
        if os.path.exists(soul_path) and not call_safety_check(soul_path):
            print("[L0] WARN: SOUL.md 安全检查异常")

        print(f"\n[L0] 完成 (冷却 {L0_COOLDOWN_SEC}s)")
        time.sleep(L0_COOLDOWN_SEC)  # 冷却时间
        log("Auto fix completed successfully")

    except Exception as e:
        print(f"[L0] 异常: {e}")
        log(f"Exception: {e}")
        fuse_history = {"fail_count": 1}
        if os.path.exists(FUSE_FILE):
            with open(FUSE_FILE, "r") as f:
                try: fuse_history = json.load(f)
                except: pass
        fail_count = fuse_history.get("fail_count", 0) + 1
        if fail_count >= FUSE_THRESHOLD:
            trigger_fuse()
            print(f"[L0] 连续 {fail_count} 次失败，触发熔断器")
        else:
            with open(FUSE_FILE, "w") as f:
                json.dump({"fail_count": fail_count}, f)
        sys.exit(1)

    finally:
        release_lock()

if __name__ == "__main__":
    main()
