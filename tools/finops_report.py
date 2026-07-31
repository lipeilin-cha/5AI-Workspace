#!/usr/bin/env python3
"""WinClaw v1.5 - FinOps Report (成本报表)
功能：统计月度 API 调用成本，水位监控
"""

import json, os, sys, subprocess
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "finops.log")

# 模型成本单价（元/1000 tokens）
MODEL_COSTS = {
    "GLM-4-Flash": 0.0,
    "Qwen3.6-35b": 0.0,
    "Agnes-2.0": 0.0,
    "DeepSeek-V4-Flash": 0.0,
    "DeepSeek-V4-Pro": 0.008,
}

def estimate_monthly_cost():
    """估算月度 API 调用成本"""
    total_cost = 0.0
    # 从 openclaw.json 获取当前 provider 配置
    config_path = os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json")
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            providers = cfg.get("providers", {})
            for name, prov in providers.items():
                model = prov.get("model", "unknown")
                cost = MODEL_COSTS.get(model, 0.001)
                total_cost += cost * 1000  # 粗略估算
        except:
            pass

    return total_cost

def monthly_report():
    """生成月度成本报告"""
    print("=" * 50)
    print("  WinClaw FinOps 月度成本报告")
    print(f"  生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 50)

    # 预算上限（假设月预算 300 元）
    monthly_budget = 300.0
    est_cost = estimate_monthly_cost()

    print(f"\n  月度预算上限: ¥{monthly_budget:.2f}")
    print(f"  预估月度成本: ¥{est_cost:.2f}")
    water_level = (est_cost / monthly_budget) * 100 if monthly_budget > 0 else 0
    print(f"  成本水位: {water_level:.1f}%")

    if water_level <= 20:
        print(f"  状态: 🟢 HEALTHY (≤20%)")
    elif water_level <= 50:
        print(f"  状态: 🟡 WARNING (20-50%)")
    elif water_level <= 80:
        print(f"  状态: 🟠 CRITICAL (50-80%)")
    else:
        print(f"  状态: 🔴 OVER BUDGET (>80%)")

    # 免费模型占比
    free_count = sum(1 for c in MODEL_COSTS.values() if c == 0)
    total_models = len(MODEL_COSTS)
    free_ratio = (free_count / total_models) * 100
    print(f"\n  免费模型占比: {free_count}/{total_models} ({free_ratio:.0f}%)")

    print(f"\n  成本控制建议:")
    print(f"  - 免费模型(GLMF/Qwen/Agnes/NIM): 优先使用")
    print(f"  - DeepSeek V4-Pro: 仅 hard/责任类任务使用")
    print(f"  - 当前配置多 provider 路由可自动降级")

    _log(f"Monthly cost report: ¥{est_cost:.2f}, water level: {water_level:.1f}%")
    return {"estimated_cost": est_cost, "water_level": water_level}

def _log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

if __name__ == "__main__":
    if "--monthly" in sys.argv:
        monthly_report()
    elif "--quick" in sys.argv:
        est = estimate_monthly_cost()
        print(f"Estimated monthly cost: ¥{est:.2f}")
    else:
        monthly_report()
