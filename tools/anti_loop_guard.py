#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Anti Loop Guard (防循环守卫)
功能：防止自愈逻辑陷入死循环。
"""
import os, sys, json, time
from datetime import datetime, timedelta

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
STATE_FILE = os.path.join(VAULT, "cross_index", "loop_guard.json")

def check_loop(max_per_hour=10):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    state = {"count": 0, "hour_start": datetime.now().timestamp()}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            state = json.load(f)
    
    now = datetime.now().timestamp()
    if now - state["hour_start"] > 3600:
        state["count"] = 0
        state["hour_start"] = now
    
    state["count"] += 1
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)
    
    if state["count"] > max_per_hour:
        print("[LOOPGUARD] LOOP DETECTED! Too many recoveries in one hour.")
        sys.exit(2)  # 特殊退出码，通知外部熔断
    return True

if __name__ == "__main__":
    check_loop()
