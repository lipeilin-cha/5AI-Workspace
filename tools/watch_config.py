#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""watch_config.py - ??????????????"""

import os
import sys
import time
import json
import subprocess
import logging
from pathlib import Path

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPDATA = os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming"))
TARGET_PATH = os.path.join(APPDATA, "winclaw", ".openclaw", "openclaw.json")
RESTORE_SCRIPT = os.path.join(WINCLAW_HOME, "tools", "restore_golden.py")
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

def main():
    logger = setup_logging()
    logger.info("===== watch_config ?? =====")
    logger.info("WINCLAW_HOME: %s", WINCLAW_HOME)
    logger.info("APPDATA: %s", APPDATA)
    logger.info("??????: %s", TARGET_PATH)
    
    # ????????????
    if not os.path.exists(TARGET_PATH):
        logger.warning("?????????: %s", TARGET_PATH)
        logger.warning("?????????...")
    
    last_mtime = None
    if os.path.exists(TARGET_PATH):
        last_mtime = os.path.getmtime(TARGET_PATH)
        logger.info("???? mtime: %s", last_mtime)
    
    logger.info("????????...")
    
    while True:
        try:
            time.sleep(3)
            if not os.path.exists(TARGET_PATH):
                continue
            current_mtime = os.path.getmtime(TARGET_PATH)
            if last_mtime is not None and current_mtime != last_mtime:
                logger.info("????????????")
                try:
                    subprocess.run([sys.executable, RESTORE_SCRIPT, "--force"], timeout=30)
                    logger.info("????")
                except Exception as e:
                    logger.error("????: %s", e)
                last_mtime = current_mtime
            elif last_mtime is None:
                last_mtime = current_mtime
        except KeyboardInterrupt:
            logger.info("?????????")
            break
        except Exception as e:
            logger.error("??????: %s", e)

if __name__ == "__main__":
    main()
