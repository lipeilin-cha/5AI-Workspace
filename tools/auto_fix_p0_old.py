#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Auto Fix P0 (L0 自愈核心)
功能：包含熔断器逻辑，3次失败后跳闸30分钟。
"""
import os, sys, json, time
from datetime import datetime, timedelta

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
STATE_FILE = os.path.join(VAULT, "cross_index", "auto_fix_state.json")
LOG_FILE = os.path.join(VAULT, "logs", "auto_fix.log")

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {"failures": 0, "last_failure": 0, "tripped_until": 0}

def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)

def trip_breaker(state):
    state["tripped_until"] = (datetime.now() + timedelta(minutes=30)).timestamp()
    save_state(state)
    log("CIRCUIT BREAKER TRIPPED for 30 minutes.")

def attempt_fix():
    # 调用 emergency_kill.py 释放端口，然后重启
    ek = os.path.join(VAULT, "tools", "emergency_kill.py")
    if os.path.exists(ek):
        os.system(f'python "{ek}"')
    # 重启 gateway（通过计划任务或原生运行）
    os.system('powershell -Command "Start-ScheduledTask -TaskName WinClaw-Native-Run"')
    log("Attempted auto-fix: killed processes and restarted gateway.")

if __name__ == "__main__":
    state = load_state()
    now = datetime.now().timestamp()
    
    # 检查是否已跳闸
    if state["tripped_until"] > now:
        log(f"Circuit breaker active until {datetime.fromtimestamp(state['tripped_until'])}. Skipping.")
        sys.exit(0)
    
    # 检查健康
    hp = os.path.join(VAULT, "tools", "health_probe.py")
    if os.path.exists(hp):
        result = os.system(f'python "{hp}" > nul 2>&1')
        if result == 0:
            # 健康，重置失败计数
            state["failures"] = 0
            save_state(state)
            log("Health check passed. Reset failure count.")
            sys.exit(0)
    
    # 不健康，增加失败计数
    state["failures"] += 1
    state["last_failure"] = now
    log(f"Health check failed. Failures: {state['failures']}")
    
    if state["failures"] >= 3:
        trip_breaker(state)
    else:
        attempt_fix()
        save_state(state)
