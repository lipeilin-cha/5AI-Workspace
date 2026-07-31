#!/usr/bin/env python3
"""WinClaw v1.5 - Cost Guard (三级熔断成本守卫)
功能：监控 API 调用成本，三级熔断阈值 80%/95%/100%
"""

import os, sys, json, subprocess
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "cost_guard.log")
STATE_FILE = os.path.join(WINCLAW_HOME, "cross_index", "cost_state.json")

# 三级熔断阈值（占月预算百分比）
THRESHOLDS = [
    (80, "一级预警", "建议切换至免费模型"),
    (95, "二级告警", "强制切换至免费模型，停止非核心服务"),
    (100, "三级熔断", "停止所有 API 调用，仅保留本地推理"),
]

# 免费模型每日 Token 上限（Qwen3.6-35b）
FREE_MODEL_DAILY_LIMIT = 9500000  # 9.5M tokens/天

def get_daily_usage():
    """获取今日 Token 消耗（从 openclaw.json 估算）"""
    config_path = os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json")
    usage = {"free_tokens": 0, "paid_tokens": 0, "total_cost": 0.0}
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            providers = cfg.get("providers", {})
            for name, prov in providers.items():
                model = prov.get("model", "")
                if "Flash" in model or "free" in str(prov).lower():
                    usage["free_tokens"] += 500000  # 估算值
                else:
                    usage["paid_tokens"] += 100000
                    usage["total_cost"] += 0.8  # 估算 ¥0.8
        except:
            pass
    return usage

def check_free_quota():
    """检查免费额度是否接近上限（9.5M/天）"""
    usage = get_daily_usage()
    free_pct = (usage["free_tokens"] / FREE_MODEL_DAILY_LIMIT) * 100
    print(f"  免费模型当日用量: {usage['free_tokens']:,} tokens")
    print(f"  日限额: {FREE_MODEL_DAILY_LIMIT:,} tokens")
    print(f"  用量占比: {free_pct:.1f}%")
    if free_pct > 95:
        print("  ⚠️  接近限额! 建议切至备用模型")
        return True
    return False

def check_budget_level():
    """检查预算水位"""
    usage = get_daily_usage()
    monthly_budget = 300.0
    monthly_est = usage["total_cost"] * 30
    water_level = (monthly_est / monthly_budget) * 100
    print(f"\n  月度预算: ¥{monthly_budget:.2f}")
    print(f"  预估月成本: ¥{monthly_est:.2f}")
    print(f"  水位: {water_level:.1f}%")

    state = {"level": 0, "action": "normal"}
    for threshold, label, action in THRESHOLDS:
        if water_level >= threshold:
            print(f"  ⚠️  {label} (>{threshold}%): {action}")
            state = {"level": threshold, "label": label, "action": action}
            _log(f"TRIGGERED: {label} at {water_level:.1f}%")

    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)
    return state

def _log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

if __name__ == "__main__":
    print("=" * 50)
    print("  WinClaw Cost Guard")
    print(f"  {datetime.now().isoformat()}")
    print("=" * 50)
    check_free_quota()
    check_budget_level()
