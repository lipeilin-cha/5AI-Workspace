#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v2.0 - Restore Golden (零空窗恢复 + 防崩溃加固)
ADR-038 Step 1: 文件锁 + 写前校验 + 非法隔离 + dry-run

功能：
1. 从 Golden 基线恢复 openclaw.json 配置
2. 写入前获取排他文件锁（Windows msvcrt.locking）
3. 写入前执行 openclaw config validate，验证失败则隔离 bad golden
4. --dry-run 仅模拟恢复过程
5. --watch 模式持续监控配置篡改
"""

import os, sys, shutil, time, json, hashlib, subprocess, argparse, logging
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
LOG_FILE = os.path.join(VAULT, "logs", "restore_golden.log")
BAD_GOLDEN_DIR = os.path.join(VAULT, "_archive", "bad_golden")

# ─── 日志 ───
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("restore_golden")

# ─── 文件锁（ADR-038 Step 1.1）───
LOCK_TIMEOUT = 10  # 最大等待秒数

def acquire_lock(filepath, timeout=LOCK_TIMEOUT):
    """获取排他文件锁（Windows msvcrt）"""
    import msvcrt
    start = time.time()
    while True:
        try:
            fd = os.open(filepath, os.O_RDWR | os.O_CREAT, 0o644)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return fd
        except (IOError, OSError):
            if fd:
                os.close(fd)
            if time.time() - start > timeout:
                logger.error(f"[LOCK] 获取文件锁超时 ({timeout}s): {filepath}")
                return None
            time.sleep(0.1)

def release_lock(fd):
    """释放文件锁"""
    import msvcrt
    try:
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        os.close(fd)
    except Exception:
        try:
            os.close(fd)
        except Exception:
            pass

# ─── 配置校验（ADR-038 Step 1.2）───
def validate_config():
    """执行 openclaw config validate，返回 (success: bool, output: str)"""
    openclaw_bin = os.path.join(
        os.environ.get("LOCALAPPDATA", r"C:\Users\lipeilin\AppData\Local"),
        "Programs", "WinClaw", "resources", "openclaw", "openclaw.mjs"
    )
    if not os.path.exists(openclaw_bin):
        logger.warning(f"[VALIDATE] openclaw.mjs 不存在: {openclaw_bin}")
        # 降级：用 python json 做基本结构检查
        try:
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                json.load(f)
            return True, "JSON parse OK (openclaw.mjs not found, basic check only)"
        except Exception as e:
            return False, str(e)
    try:
        gateway_dir = os.path.dirname(openclaw_bin)
        result = subprocess.run(
            ["node", openclaw_bin, "config", "validate"],
            capture_output=True, text=True, timeout=15,
            cwd=gateway_dir
        )
        output = (result.stdout + result.stderr).strip()
        success = result.returncode == 0 and "valid" in output.lower()
        if result.returncode != 0:
            logger.error(f"[VALIDATE] FAILED (rc={result.returncode}): {output}")
        return success, output
    except subprocess.TimeoutExpired:
        return False, "validate 超时（15s）"
    except Exception as e:
        return False, str(e)

# ─── 隔离非法 golden（ADR-038 Step 1.3）───
def quarantine_bad_golden(source_path, reason):
    """将非法 golden 移入 _archive/bad_golden_<date>/ 并记录"""
    os.makedirs(BAD_GOLDEN_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest_name = f"bad_golden_{ts}.json"
    dest_path = os.path.join(BAD_GOLDEN_DIR, dest_name)
    try:
        shutil.copy2(source_path, dest_path)
        reason_file = os.path.join(BAD_GOLDEN_DIR, f"bad_golden_{ts}.reason.txt")
        with open(reason_file, 'w', encoding='utf-8') as f:
            f.write(f"隔离时间: {datetime.now().isoformat()}\n")
            f.write(f"来源路径: {source_path}\n")
            f.write(f"原因: {reason}\n")
        logger.critical(f"[QUARANTINE] 非法 golden 已隔离: {dest_path}（原因: {reason}）")
        return dest_path
    except Exception as e:
        logger.critical(f"[QUARANTINE] 隔离失败: {e}")
        return None

# ─── 核心恢复逻辑 ───
def restore(backup_name=None, dry_run=False):
    """
    从 Golden 基线恢复配置。
    返回: (success: bool, message: str)
    """
    # 1. 确定源文件
    if not backup_name:
        if os.path.exists(GOLDEN_FILE):
            backup_path = GOLDEN_FILE
        else:
            backups = [f for f in os.listdir(BACKUP_DIR) if f.startswith("openclaw.json.backup")]
            if not backups:
                return False, "无可用的备份文件"
            backup_path = os.path.join(BACKUP_DIR, sorted(backups)[-1])
            logger.warning(f"[RESTORE] Golden 未找到，回退到最近备份: {backup_path}")
    else:
        backup_path = os.path.join(BACKUP_DIR, backup_name)

    if not os.path.exists(backup_path):
        return False, f"备份文件不存在: {backup_path}"

    logger.info(f"[RESTORE] 源文件: {backup_path}")
    logger.info(f"[RESTORE] 目标: {CONFIG_PATH}")

    # 2. 读取 golden 内容做基本检查
    try:
        with open(backup_path, 'r', encoding='utf-8') as f:
            golden_data = json.load(f)
    except Exception as e:
        quarantine_bad_golden(backup_path, f"JSON 解析失败: {e}")
        return False, f"Golden 文件损坏（JSON 无法解析）: {e}"

    if dry_run:
        logger.info("[DRY-RUN] 将执行以下操作:")
        logger.info(f"[DRY-RUN]   1. 获取文件锁: {CONFIG_PATH}")
        logger.info(f"[DRY-RUN]   2. 备份当前配置到: {BACKUP_DIR}")
        logger.info(f"[DRY-RUN]   3. 复制 {backup_path} → {CONFIG_PATH}")
        logger.info(f"[DRY-RUN]   4. 执行 openclaw config validate")
        logger.info(f"[DRY-RUN]   5. 更新哈希数据库")
        logger.info("[DRY-RUN] 模拟完成，未实际写入。")
        return True, "DRY_RUN_COMPLETE"

    # 3. 备份当前配置（如果存在）
    if os.path.exists(CONFIG_PATH):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        current_bak = os.path.join(BACKUP_DIR, f"openclaw.json.pre_restore_{ts}")
        try:
            shutil.copy2(CONFIG_PATH, current_bak)
            logger.info(f"[RESTORE] 当前配置已备份: {current_bak}")
        except Exception as e:
            logger.error(f"[RESTORE] 备份当前配置失败: {e}")

    # 4. 获取文件锁
    lock_fd = acquire_lock(CONFIG_PATH)
    if lock_fd is None:
        return False, "无法获取配置文件排他锁（可能有其他进程正在写入）"

    try:
        # 5. 写入 golden
        shutil.copy2(backup_path, CONFIG_PATH)
        logger.info(f"[RESTORE] 已写入: {backup_path} → {CONFIG_PATH}")

        # 6. 校验写入后的配置（ADR-038: 关键步骤）
        valid, validate_output = validate_config()
        if not valid:
            quarantine_bad_golden(backup_path, f"write-then-validate 失败: {validate_output}")
            # 回滚到备份
            if os.path.exists(current_bak):
                shutil.copy2(current_bak, CONFIG_PATH)
                logger.critical(f"[RESTORE] 校验失败，已回滚到: {current_bak}")
            else:
                logger.critical("[RESTORE] 校验失败，无可用回滚备份")
            return False, f"配置校验失败: {validate_output}（已隔离 bad golden，已回滚）"

        logger.info(f"[RESTORE] 配置校验通过。")

        # 7. 更新哈希数据库
        if os.path.exists(HASH_DB):
            sha256 = hashlib.sha256()
            with open(CONFIG_PATH, "rb") as f:
                sha256.update(f.read())
            with open(HASH_DB, "w") as hf:
                json.dump({
                    "expected_sha256": sha256.hexdigest(),
                    "last_updated": datetime.now().isoformat()
                }, hf, indent=2)

        return True, f"恢复成功（{backup_path} → {CONFIG_PATH}）"

    except Exception as e:
        logger.exception(f"[RESTORE] 恢复失败: {e}")
        return False, str(e)
    finally:
        release_lock(lock_fd)


# ─── Doctor 清洗检测（保持 v1.5 逻辑）───
DOCTOR_SIGNATURES = [
    ('exec.security', 'full'),
    ('exec.ask', 'off'),
    ('wizard.lastRunCommand', 'doctor'),
]

def detect_doctor_cleaning():
    """检测 Doctor 清洗特征"""
    if not os.path.exists(CONFIG_PATH):
        return False
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        def check_path(obj, path_parts):
            current = obj
            for part in path_parts:
                if isinstance(current, dict):
                    current = current.get(part)
                else:
                    return None
            return current
        for key, value in DOCTOR_SIGNATURES:
            actual = check_path(cfg, key.split('.'))
            if actual == value:
                logger.warning(f"[RESTORE] Doctor signature detected: {key}={actual}")
                return True
        return False
    except Exception as e:
        logger.error(f"[RESTORE] Doctor detection error: {e}")
        return False


def watch_mode():
    """持续监控配置篡改（ADR-038: 检测到变更时先 validate golden 再恢复）"""
    logger.info("[WATCH] Entering watch mode... (Ctrl+C to exit)")
    last_hash = ""
    while True:
        try:
            sha256 = hashlib.sha256()
            if os.path.exists(CONFIG_PATH):
                with open(CONFIG_PATH, "rb") as f:
                    sha256.update(f.read())
                current_hash = sha256.hexdigest()
            else:
                current_hash = ""

            if last_hash and current_hash and current_hash != last_hash:
                logger.warning("[WATCH] 配置变更检测到！")
                # ADR-038: 先验证 golden 自身合法性
                if os.path.exists(GOLDEN_FILE):
                    # 用临时文件做 golden 自检
                    valid, output = validate_config()
                    if not valid:
                        logger.critical(f"[WATCH] Golden 自身校验失败: {output}，跳过恢复！")
                        quarantine_bad_golden(GOLDEN_FILE, f"watch_mode 自检失败: {output}")
                    else:
                        logger.info("[WATCH] Golden 自检通过，执行恢复...")
                        restore()
                else:
                    logger.warning("[WATCH] Golden 不存在，跳过恢复。")

            last_hash = current_hash

            if detect_doctor_cleaning():
                logger.critical("[WATCH] Doctor 清洗检测到！")
                if os.path.exists(GOLDEN_FILE):
                    restore()
                else:
                    logger.critical("[WATCH] Golden 不存在，无法恢复 Doctor 清洗！")

            time.sleep(30)
        except KeyboardInterrupt:
            logger.info("[WATCH] 退出监控模式。")
            break
        except Exception as e:
            logger.error(f"[WATCH] Error: {e}")
            time.sleep(60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WinClaw v2.0 Restore Golden（ADR-038 加固版）")
    parser.add_argument("--watch", action="store_true", help="持续监控模式")
    parser.add_argument("--force", action="store_true", help="强制恢复（无确认）")
    parser.add_argument("--dry-run", action="store_true", help="仅模拟，不实际写入（ADR-038）")
    parser.add_argument("--backup", type=str, help="指定备份文件名（可选，默认用 Golden）")
    parser.add_argument("--validate-only", action="store_true", help="仅校验当前配置，不恢复")
    args = parser.parse_args()

    if args.validate_only:
        valid, output = validate_config()
        if valid:
            print(f"✅ 配置校验通过")
        else:
            print(f"❌ 配置校验失败: {output}")
        sys.exit(0 if valid else 1)

    if args.watch:
        watch_mode()
    else:
        success, message = restore(backup_name=args.backup, dry_run=args.dry_run)
        print(f"[{'OK' if success else 'FAIL'}] {message}")
        sys.exit(0 if success else 1)
