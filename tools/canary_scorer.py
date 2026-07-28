#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Canary Scorer (金丝雀测试)
功能：定期对核心模型进行基准测试，评估模型表现，用于 L1 自愈决策。
"""

import sys
import os
import json
import random
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "canary.log")

# 模拟的金丝雀测试用例（基准问题）
CANARY_TEST_CASES = [
    {"prompt": "What is 2+2?", "expected_keywords": ["4", "four"], "type": "math"},
    {"prompt": "Define 'sovereignty'.", "expected_keywords": ["authority", "control", "independent"], "type": "definition"},
    {"prompt": "Summarize: The quick brown fox jumps over the lazy dog.", "expected_keywords": ["fox", "dog"], "type": "summarization"}
]

def evaluate_response(prompt_data, response_text):
    """模拟评估模型回复的质量"""
    score = 0.0
    if not response_text:
        return 0.0
    
    response_lower = response_text.lower()
    for keyword in prompt_data["expected_keywords"]:
        if keyword in response_lower:
            score += 1.0 / len(prompt_data["expected_keywords"])
    
    # 模拟随机波动（现实中这里会调用真实的 LLM API）
    noise = random.uniform(-0.1, 0.1)
    return max(0.0, min(1.0, score + noise))

def run_canary():
    """执行金丝雀测试"""
    # 随机选择一个测试用例
    test_case = random.choice(CANARY_TEST_CASES)
    
    # 模拟模型调用（这里不真调 API，只模拟结果）
    # 在真实场景中，这里会调用 openclaw 的本地模型接口
    simulated_response = f"Simulated response for: {test_case['prompt']}"
    score = evaluate_response(test_case, simulated_response)
    
    # 记录结果
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    timestamp = datetime.now().isoformat()
    
    result = {
        "timestamp": timestamp,
        "prompt_type": test_case["type"],
        "score": round(score, 4),
        "threshold": 0.85,  # 及格线
        "status": "PASS" if score >= 0.85 else "FAIL"
    }
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(result) + "\n")
    
    print(f"[CANARY] Score: {result['score']:.2f} Status: {result['status']}")
    
    # 如果分数过低，触发警报（L1 信号）
    if result["status"] == "FAIL":
        print(f"[CANARY] WARNING: Low score detected! Potential model degradation.")
        # 这里可以触发 trigger_evolution.py 或切换模型的脚本
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(run_canary())
