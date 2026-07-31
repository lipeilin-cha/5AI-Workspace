#!/usr/bin/env python3
"""WinClaw v1.5 - L2 Circuit Break Test (熔断降级测试)
功能：模拟 API 超时，触发 L2 熔断降级
"""

import json, os, sys, time
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "l2_circuit_break.log")

MAX_RETRIES = 3
COOLDOWN_SEC = 300   # L2 冷却时间 5 分钟

def simulate_api_call():
    """模拟 API 调用（测试用：随机超时）"""
    import random
    time.sleep(0.1)
    if random.random() < 0.8:  # 80% 概率超时
        raise TimeoutError("模拟 API 超时")
    return {"status": "ok", "data": "test_response"}

def trigger_circuit_break():
    """触发熔断降级"""
    ts = datetime.now().isoformat()
    log = (
        f"[L2 CIRCUIT BREAK] {ts}\n"
        f"  触发条件: 连续 {MAX_RETRIES} 次 API 超时\n"
        f"  动作: 停止非核心服务\n"
        f"  保留: Gateway + Heartbeat\n"
        f"  冷却: {COOLDOWN_SEC}s ({COOLDOWN_SEC//60}min)\n"
    )
    print(log)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log + "\n")
    return {"status": "circuit_open", "triggered_at": ts}

def test():
    print("=" * 50)
    print("  L2 熔断降级测试")
    print(f"  连续超时阈值: {MAX_RETRIES} 次")
    print("=" * 50)
    failures = 0
    for i in range(MAX_RETRIES):
        try:
            simulate_api_call()
            print(f"\n  第 {i+1} 次调用: 成功")
            break
        except TimeoutError as e:
            failures += 1
            print(f"\n  第 {i+1} 次调用: {e}")
    if failures >= MAX_RETRIES:
        print(f"\n  判定: 触发熔断!")
        result = trigger_circuit_break()
        print(f"  结果: {json.dumps(result, ensure_ascii=False)}")
    else:
        print(f"\n  判定: 正常，无需熔断")

if __name__ == "__main__":
    test()
