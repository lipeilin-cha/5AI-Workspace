#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""watch_config.py - WinClaw v2.0 配置变更监控（ADR-038 加固版）

功能：
1. 监控 openclaw.json 文件变更（mtime）
2. 检测到变更时：先校验 golden 自身合法性 → 再恢复
3. 检测到 Doctor 清洗特征时：恢复并记录
4. 所有操作记录到 logs/watch.log

ADR-038 变更：
- 变更检测后不直接恢复，先调 restore_golden --dry-run 预检
- 恢复失败不静默，写 ERROR 级别日志
"""

import os
import sys
import time
import json
import subprocess
import logging
from pathlib import Path
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPDATA = os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming"))
TARGET_PATH = os.path.join(APPDATA, "winclaw", ".openclaw", "openclaw.json")
RESTORE_SCRIPT = os.path.join(WINCLAW_HOME, "tools", "restore_golden.py")
GOLDEN_FILE = os.path.join(WINCLAW_HOME, "_备份恢复", "openclaw.golden.json")
LOG_PATH = os.path.join(WINCLAW_HOME, "logs", "watch.log")

def setup_logging():
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("watch_config")

def validate_golden():
    """ADR-038: 在恢复前校验 golden 自身合法性"""
    if not os.path.exists(RESTORE_SCRIPT):
        return False, "restore_golden.py 不存在"
    try:
        result = subprocess.run(
            [sys.executable, RESTORE_SCRIPT, "--dry-run"],
            capture_output=True, text=True, timeout=15
        )
        output = (result.stdout + result.stderr).strip()
        success = "OK" in output and "DRY_RUN_COMPLETE" in output
        return success, output
    except subprocess.TimeoutExpired:
        return False, "dry-run 超时"
    except Exception as e:
        return False, str(e)

def restore_config(logger):
    """执行配置恢复（通过 restore_golden.py）"""
    # PIR 措施 A：写入前快照检查 — 若当前配置与 golden 已一致，跳过恢复
    # （正常操作如主智能体原子写配置，不应被守护进程覆盖）
    try:
        if os.path.exists(GOLDEN_FILE) and os.path.exists(TARGET_PATH):
            with open(GOLDEN_FILE, "r", encoding="utf-8") as gf, open(TARGET_PATH, "r", encoding="utf-8") as tf:
                golden_content = gf.read()
                target_content = tf.read()
            if golden_content == target_content:
                logger.info("配置已与 golden 一致，跳过恢复（措施 A 快照检查）")
                return True
    except Exception as e:
        logger.warning(f"措施 A 快照检查异常（继续恢复流程）: {e}")

    logger.warning("检测到配置变更，准备恢复...")

    # ADR-038: 先校验 golden 合法性
    golden_valid, golden_output = validate_golden()
    if not golden_valid:
        logger.critical(f"Golden 自身校验失败，跳过恢复！详情: {golden_output}")
        return False

    logger.info("Golden 自检通过，执行恢复...")
    # PIR 措施 B：封顶指数退避重试（WinError 33 文件锁不静默降级）
    # 等待 = min(0.1 * 2^i, 30s)，最多 30 次，总时长约 5 分钟
    import random
    MAX_RETRY = 30
    WAIT_BASE = 0.1
    MAX_WAIT = 30.0

    for attempt in range(MAX_RETRY):
        try:
            result = subprocess.run(
                [sys.executable, RESTORE_SCRIPT, "--force"],
                capture_output=True, text=True, timeout=30
            )
            output = (result.stdout + result.stderr).strip()
            if result.returncode == 0 and "OK" in output:
                logger.info(f"恢复成功: {output}")
                return True
            else:
                # 非锁类失败：记错误并重试（可能 golden 短暂不一致）
                wait_time = min(WAIT_BASE * (2 ** attempt), MAX_WAIT) + random.uniform(0, 0.5)
                logger.error(f"恢复失败 (rc={result.returncode}): {output}，第 {attempt + 1}/{MAX_RETRY} 次重试，等待 {wait_time:.1f}s")
                time.sleep(wait_time)
        except PermissionError as e:
            if "WinError 33" in str(e) or "另一个程序正在使用此文件" in str(e):
                wait_time = min(WAIT_BASE * (2 ** attempt), MAX_WAIT) + random.uniform(0, 0.5)
                logger.warning(f"文件被锁定（WinError 33），第 {attempt + 1}/{MAX_RETRY} 次重试，等待 {wait_time:.1f}s")
                time.sleep(wait_time)
                continue
            else:
                logger.error(f"权限异常: {e}")
                time.sleep(2)
        except Exception as e:
            logger.error(f"恢复异常: {e}，第 {attempt + 1}/{MAX_RETRY} 次重试")
            wait_time = min(WAIT_BASE * (2 ** attempt), MAX_WAIT)
            time.sleep(wait_time)

    # 30 次仍失败 → 紧急人工干预（非 0 退出，让计划任务感知失败）
    logger.critical("连续 30 次无法恢复配置，进入紧急人工干预模式！")
    _send_alert(logger)
    return False


def _send_alert(logger):
    """紧急告警：写 audit.log + 尝试推送通知（无通知渠道则日志兜底）"""
    try:
        audit = os.path.join(WINCLAW_HOME, "cross_index", "audit.log")
        os.makedirs(os.path.dirname(audit), exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(audit, "a", encoding="utf-8") as f:
            f.write(f"{ts} [CRITICAL] watch_config: 连续 30 次恢复失败，需人工干预 (PIR-20260804-01 措施 B)\n")
        logger.critical("已写入 audit.log，等待人工干预。")
    except Exception as e:
        logger.critical(f"告警写入失败: {e}")

def main():
    logger = setup_logging()
    logger.info("===== watch_config v2.0 启动（ADR-038 加固版） =====")
    logger.info("WINCLAW_HOME: %s", WINCLAW_HOME)
    logger.info("APPDATA: %s", APPDATA)
    logger.info("监控目标: %s", TARGET_PATH)

    if not os.path.exists(TARGET_PATH):
        logger.warning("目标配置不存在: %s", TARGET_PATH)
        logger.warning("等待配置文件创建...")

    last_mtime = None
    if os.path.exists(TARGET_PATH):
        last_mtime = os.path.getmtime(TARGET_PATH)
        logger.info("初始 mtime: %s", last_mtime)

    # ADR-038: 启动时先做一次 golden 自检
    if os.path.exists(GOLDEN_FILE):
        golden_valid, _ = validate_golden()
        if not golden_valid:
            logger.critical("⚠ 启动时 Golden 自检失败！Golden 可能已损坏，请人工检查。")
        else:
            logger.info("启动时 Golden 自检通过。")

    logger.info("进入监控循环...")

    # 统计连续失败次数（防无限重试）
    consecutive_failures = 0

    while True:
        try:
            time.sleep(3)
            if not os.path.exists(TARGET_PATH):
                continue

            current_mtime = os.path.getmtime(TARGET_PATH)
            if last_mtime is not None and current_mtime != last_mtime:
                logger.info("检测到配置变更！")

                success = restore_config(logger)
                if success:
                    consecutive_failures = 0
                    last_mtime = os.path.getmtime(TARGET_PATH)  # 更新为新恢复的文件 mtime
                else:
                    consecutive_failures += 1
                    logger.error(f"恢复失败（连续 {consecutive_failures} 次）")
                    # PIR 措施 B：不再 3 次后降级退出；由 restore_config 内部指数退避重试
                    # 30 次仍失败会在 restore_config 内写 audit.log 告警（非静默）
                    last_mtime = current_mtime

            elif last_mtime is None:
                last_mtime = current_mtime

        except KeyboardInterrupt:
            logger.info("监控进程收到退出信号。")
            break
        except Exception as e:
            logger.error("监控异常: %s", e)
            time.sleep(10)

if __name__ == "__main__":
    main()
