#!/usr/bin/env python3
"""WinClaw v1.5 - L1 Shadow Switch Test (影子切换测试)
功能：模拟金丝雀匹配率 < 60%，触发 L1 影子切换
"""

import json, os, sys, time
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "l1_shadow.log")

THRESHOLD = 0.6      # 金丝雀匹配率阈值
COOLDOWN_SEC = 60    # L1 冷却时间

def simulate_canary_score():
    """模拟金丝雀评分（测试用）"""
    import random
    return round(random.uniform(0.3, 0.55), 2)

def switch_shadow():
    """触发影子切换"""
    ts = datetime.now().isoformat()
    log = (
        f"[L1 SHADOW SWITCH] {ts}\n"
        f"  触发条件: 金丝雀匹配率 < {THRESHOLD*100:.0f}%\n"
        f"  模拟评分: {simulate_canary_score()}\n"
        f"  动作: 主代理 → 影子代理\n"
        f"  路由: 流量切换至影子实例\n"
        f"  冷却: {COOLDOWN_SEC}s\n"
    )
    print(log)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log + "\n")
    return {"status": "shadow_active", "triggered_at": ts}

def test():
    print("=" * 50)
    print("  L1 影子切换测试")
    print(f"  阈值: {THRESHOLD*100:.0f}%")
    print("=" * 50)
    score = simulate_canary_score()
    print(f"\n  当前金丝雀评分: {score}")
    if score < THRESHOLD:
        print(f"  判定: 触发影子切换!")
        result = switch_shadow()
        print(f"  结果: {json.dumps(result, ensure_ascii=False)}")
    else:
        print(f"  判定: 正常，无需切换")

if __name__ == "__main__":
    test()
