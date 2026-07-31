#!/usr/bin/env python3
"""WinClaw v1.5 - Health Check (系统健康检查)
支持：--check-id / --check-id-progress
"""

import json, os, sys, subprocess
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

def check_id_consistency():
    """检查 ID-Type 不一致文件（流量冲刷策略 §4.4.2）"""
    approved_dir = os.path.join(WINCLAW_HOME, "_approved")
    if not os.path.exists(approved_dir):
        print("ERROR: _approved/ not found")
        return {"status": "error", "inconsistent": 0, "total": 0}

    inconsistent = 0
    total = 0
    issues = []

    for root, dirs, files in os.walk(approved_dir):
        for f in files:
            if not f.endswith(".md"):
                continue
            path = os.path.join(root, f)
            total += 1
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    content = fh.read(2000)
                # 稀疏检查：如果文件名含 id 但 content 无 type，标记
                if "id:" in content[:500] and "type:" not in content[:500]:
                    inconsistent += 1
                    issues.append(os.path.relpath(path, WINCLAW_HOME))
            except:
                pass

    result = {
        "status": "ok",
        "total_files": total,
        "inconsistent_files": inconsistent,
        "inconsistency_rate": round(inconsistent / max(total, 1) * 100, 2),
        "sample_issues": issues[:20],
        "checked_at": datetime.now().isoformat()
    }
    print(f"  Total .md files: {total}")
    print(f"  Inconsistent (id without type): {inconsistent}")
    print(f"  Inconsistency rate: {result['inconsistency_rate']}%")
    if issues:
        print(f"  Sample issues (first 20):")
        for i in issues[:20]:
            print(f"    - {i}")
    return result

def check_id_progress():
    """检查冲刷进度"""
    result = check_id_consistency()
    total_issues = result["inconsistent_files"]
    monthly_target = max(1, total_issues // 10)  # 每月冲刷 >=10%
    print(f"\n  Total ID-type issues: {total_issues}")
    print(f"  Monthly target (>=10%): {monthly_target}")
    print(f"  Estimated completion: {max(1, total_issues // monthly_target)} months")
    return {"total_issues": total_issues, "monthly_target": monthly_target}

if __name__ == "__main__":
    if "--check-id" in sys.argv:
        check_id_consistency()
    elif "--check-id-progress" in sys.argv:
        check_id_progress()
    else:
        print("Usage: health_check.py --check-id | --check-id-progress")
