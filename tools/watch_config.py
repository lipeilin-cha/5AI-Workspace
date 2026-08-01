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
    logger.warning("检测到配置变更，准备恢复...")

    # ADR-038: 先校验 golden 合法性
    golden_valid, golden_output = validate_golden()
    if not golden_valid:
        logger.critical(f"Golden 自身校验失败，跳过恢复！详情: {golden_output}")
        return False

    logger.info("Golden 自检通过，执行恢复...")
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
            logger.error(f"恢复失败 (rc={result.returncode}): {output}")
            return False
    except Exception as e:
        logger.error(f"恢复异常: {e}")
        return False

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
                    # 3 次连续失败后降级为告警模式（不再反复尝试）
                    if consecutive_failures >= 3:
                        logger.critical("连续 3 次恢复失败，进入降级告警模式（不再自动恢复）。"
                                       "请人工检查 Golden 和当前配置状态。")
                        # 退出监控（由外部健康检查或其他机制重新拉起）
                        break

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
