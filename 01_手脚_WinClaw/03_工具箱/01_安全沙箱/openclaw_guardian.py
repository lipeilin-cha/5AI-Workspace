#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw Guardian — 工程化最终版 v4
===================================
修复: Mutex 残留死锁（改用文件锁 + 进程检测，放弃全局 Mutex）

用法:
  uv run python openclaw_guardian.py --watch           # 守护模式
  uv run python openclaw_guardian.py --bump-golden     # 从当前 openclaw.json 刷新 golden
  uv run python openclaw_guardian.py                    # 单次修复后退出
"""

import argparse, ctypes, hashlib, json, os, shutil, subprocess, sys, time

# ========================
# 配置区
# ========================
CONFIG_DIR = os.path.expandvars(
    r"C:\Users\lipeilin\AppData\Roaming\winclaw\.openclaw"
)
CONFIG_DIR = os.path.normpath(CONFIG_DIR)
TARGET = os.path.join(CONFIG_DIR, "openclaw.json")
GOLDEN = os.path.join(CONFIG_DIR, "openclaw.golden.json")
BACKUP_DIR = os.path.join(CONFIG_DIR, "backups")
LOG_PATH = os.path.join(CONFIG_DIR, "guardian.log")
LOCK_FILE = os.path.join(CONFIG_DIR, ".guardian.pid")

HEARTBEAT_EVERY = 300        # 秒：每 5 分钟打一行 heartbeat
STALE_AFTER = 900            # 秒：超过 15 分钟无 heartbeat 视为可疑
WATCH_POLL = 1               # 秒：轮询间隔
COOLDOWN_AFTER_RESTORE = 4   # 秒：还原后静默窗口，防自触发
MAX_RETRY = 5
RETRY_BASE = 0.2

# 动态字段：Doctor 常改，但不算"配置漂移"
IGNORE_PATHS = {
    "meta.lastTouchedAt",
    "meta.lastTouchedVersion",
    "wizard.lastRunCommand",
    "wizard.lastRunAt",
    "wizard.lastRunMode",
}

GOLDEN_VERSION_KEY = "_goldenVersion_"
# ========================


# ========================
# 日志
# ========================
def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    # 写入日志文件（UTF-8 完整保留）
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    # 控制台输出（过滤高位 emoji，保留中文）
    try:
        safe = ''.join(c for c in msg if ord(c) <= 0xFFFF)
        print(f"[{ts}] {safe}", flush=True)
    except Exception:
        pass


# ========================
# JSON / Hash
# ========================
def normalize(obj):
    if isinstance(obj, dict):
        return {
            k: normalize(v)
            for k, v in obj.items()
            if k != GOLDEN_VERSION_KEY and k not in IGNORE_PATHS
        }
    elif isinstance(obj, list):
        return [normalize(i) for i in obj]
    elif isinstance(obj, str):
        return obj.replace("\\", "/").strip()
    return obj


def content_hash(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ========================
# 单实例检测（文件锁 + PID 检查）
# ========================
def ensure_single_instance() -> bool:
    """通过文件锁 + PID 检查实现单实例"""
    my_pid = os.getpid()

    try:
        # 检查是否有其他 Guardian 进程在运行（文件锁）
        if os.path.exists(LOCK_FILE):
            try:
                old_pid = int(open(LOCK_FILE).read().strip())
                # 检查是否是自己
                if old_pid == my_pid:
                    pass  # 自己写的就是自己
                else:
                    import psutil
                    if psutil.pid_exists(old_pid):
                        log(f"已有 Guardian 实例运行，PID={old_pid}，退出")
                        return False
                    else:
                        log(f"旧 Guardian 进程(PID={old_pid})已死亡，清理锁文件")
                        os.unlink(LOCK_FILE)
            except (ValueError, FileNotFoundError):
                if os.path.exists(LOCK_FILE):
                    os.unlink(LOCK_FILE)

        # 写入当前 PID
        with open(LOCK_FILE, "w") as f:
            f.write(str(my_pid))

        # 简单清理：只清理死锁文件，不杀进程
        # （杀进程容易误杀 uv run 创建的临时进程，导致退出）

    except Exception as e:
        log(f"单实例检查异常（非致命）: {e}")

    return True


def cleanup_lock():
    """清理锁文件"""
    try:
        if os.path.exists(LOCK_FILE):
            os.unlink(LOCK_FILE)
    except Exception:
        pass


# ========================
# Doctor 清洗检测
# ========================
def is_doctor_wash(cfg):
    """判断是否被 Doctor 清洗"""
    if cfg.get('tools', {}).get('exec', {}).get('security') == 'full':
        return True
    if cfg.get('tools', {}).get('exec', {}).get('ask') == 'off':
        return True
    if cfg.get('tavily', {}).get('enabled') != True:
        return True
    if cfg.get('gateway', {}).get('port') != 18789:
        return True
    return False


# ========================
# 原子还原
# ========================
def atomic_restore(force: bool = False) -> bool:
    if not os.path.exists(GOLDEN):
        log("✗ golden 不存在，跳过")
        return False

    # golden 合法性
    try:
        _load_json(GOLDEN)
    except Exception as e:
        log(f"✗ golden JSON 非法: {e}")
        return False

    if not force and os.path.exists(TARGET):
        try:
            hc = content_hash(TARGET)
            hg = content_hash(GOLDEN)
            if hc == hg:
                log("✓ 配置与 golden 一致，无需还原")
                return False
        except Exception:
            pass

    # 强制检测：Doctor 清洗特征
    if TARGET:
        try:
            cfg = _load_json(TARGET)
            if is_doctor_wash(cfg):
                log("⚠ 检测到 Doctor 清洗特征，强制还原...")
                force = True
        except Exception:
            pass

    # 备份
    ts = time.strftime("%Y%m%d_%H%M%S")
    if os.path.exists(TARGET):
        try:
            shutil.copy2(TARGET, os.path.join(BACKUP_DIR, f"openclaw.{ts}.json"))
            log("📦 已备份当前配置")
        except Exception:
            pass

    tmp = TARGET + ".new"
    try:
        shutil.copy2(GOLDEN, tmp)
    except Exception as e:
        log(f"✗ 无法写临时文件: {e}")
        return False

    # MoveFileExW 重试
    MR = 0x1  # MOVEFILE_REPLACE_EXISTING
    MW = 0x8  # MOVEFILE_WRITE_THROUGH

    for attempt in range(1, MAX_RETRY + 1):
        try:
            ret = ctypes.windll.kernel32.MoveFileExW(
                ctypes.c_wchar_p(tmp),
                ctypes.c_wchar_p(TARGET),
                ctypes.c_uint(MR | MW)
            )
            if ret:
                log(f"✅ 原子还原成功（第 {attempt} 次尝试）")
                return True
            else:
                err = ctypes.GetLastError()
                log(f"⚠ MoveFileEx 失败，错误码={err}，第 {attempt}/{MAX_RETRY}")
                time.sleep(RETRY_BASE * (2 ** (attempt - 1)))
        except Exception as e:
            log(f"❌ MoveFileEx 异常: {e}")
            time.sleep(RETRY_BASE * (2 ** (attempt - 1)))

    # 兜底：直接覆盖写
    try:
        with open(TARGET, 'w', encoding='utf-8') as f:
            with open(GOLDEN, 'r', encoding='utf-8') as g:
                f.write(g.read())
        log("✅ 使用直接覆盖兜底成功")
        return True
    except Exception as e:
        log(f"❌ 所有重试均失败: {e}")
        return False


def restart_gw():
    """重启 Gateway"""
    try:
        r = subprocess.run(
            ["openclaw", "gateway", "restart"],
            capture_output=True, text=True, timeout=15
        )
        log(f"🔄 gateway restart rc={r.returncode}")
    except Exception as e:
        log(f"🔄 gateway restart err: {e}")


# ========================
# Golden 版本标记 & bump
# ========================
def read_golden_version() -> str:
    try:
        d = _load_json(GOLDEN)
        return d.get(GOLDEN_VERSION_KEY, "(unversioned)")
    except Exception:
        return "(unreadable)"


def bump_golden():
    """从当前 openclaw.json 刷新 golden"""
    if not os.path.exists(TARGET):
        log("✗ openclaw.json 不存在，无法 bump")
        return

    tmp_golden = GOLDEN + ".next"
    try:
        data = _load_json(TARGET)
    except Exception as e:
        log(f"✗ 当前 openclaw.json 非法 JSON，拒绝 bump: {e}")
        return

    data[GOLDEN_VERSION_KEY] = time.strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        with open(tmp_golden, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=False)
            f.write("\n")
        os.replace(tmp_golden, GOLDEN)
        log(f"✅ golden bumped → {read_golden_version()}")
    except Exception as e:
        log(f"✗ bump 失败: {e}")


# ========================
# 心跳 + Watch Loop
# ========================
def config_ok() -> bool:
    """快速检查当前配置是否正常"""
    try:
        cfg = _load_json(TARGET)
        return not is_doctor_wash(cfg)
    except Exception:
        return False


def watch_loop():
    log(f"👁 watch start poll={WATCH_POLL}s target={TARGET}")
    last_hash = ""
    last_beat = 0.0
    last_restore_time = 0.0
    cooldown_until = 0.0

    try:
        last_hash = content_hash(TARGET)
        log(f"watch initial hash={last_hash[:12]}")
    except Exception:
        pass

    while True:
        now = time.time()

        try:
            if now >= cooldown_until and os.path.exists(TARGET):
                h = content_hash(TARGET)
                if h != last_hash:
                    log(f"[drift] hash {last_hash[:12]}->{h[:12]}")
                    last_hash = h
                    if atomic_restore():
                        cooldown_until = now + COOLDOWN_AFTER_RESTORE
                        last_restore_time = now
                        time.sleep(1)
                        restart_gw()
                    else:
                        last_hash = h

        except Exception as e:
            log(f"[watch err] {e}")

        # 心跳
        if now - last_beat >= HEARTBEAT_EVERY:
            log(f"[heartbeat] alive golden={read_golden_version()} pid={os.getpid()}")
            last_beat = now

            # 心跳超时告警：连续 5 分钟以上还原失败且配置仍异常
            if last_restore_time > 0 and (now - last_restore_time) > 300:
                if not config_ok():
                    log("⚠ [ALERT] 连续还原失败超过 5 分钟，可能存在不可逆配置问题")

        time.sleep(WATCH_POLL)


# ========================
# Main
# ========================
def main():
    parser = argparse.ArgumentParser(description="OpenClaw Guardian — 工程化最终版 v4")
    parser.add_argument("--watch", action="store_true", help="启动监听模式（后台守护）")
    parser.add_argument("--bump-golden", action="store_true", help="从当前 openclaw.json 刷新 golden")
    args = parser.parse_args()

    if args.bump_golden:
        bump_golden()
        return

    if not ensure_single_instance():
        sys.exit(0)

    try:
        # 开机即修
        if atomic_restore(force=False):
            restart_gw()

        if args.watch:
            watch_loop()
        else:
            log("（无 --watch，单次修复后退出）")

    except KeyboardInterrupt:
        log("🛑 用户中断")
    finally:
        cleanup_lock()


if __name__ == "__main__":
    main()
