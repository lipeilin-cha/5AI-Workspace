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


def check_ttl():
    """TTL 检测（§3.1.6-2/3，技术债 #3）：
    - FAQ 候选 TTL: 超过 180 天未转正的候选标记过期（180 天 FAQ TTL）
    - 休眠检测: 超过 90 天未更新的知识文件标记休眠（90 天休眠检测）
    输出供验证器 must-exist 判定（有输出=PASS）。
    """
    from datetime import datetime

    now = datetime.now()
    faq_dir = os.path.join(WINCLAW_HOME, "wiki", "faq", "candidates")
    approved_dir = os.path.join(WINCLAW_HOME, "_approved")

    # 1) FAQ 候选 TTL（180 天）
    faq_expired = 0
    faq_total = 0
    if os.path.isdir(faq_dir):
        for fn in os.listdir(faq_dir):
            if not fn.endswith(".md"):
                continue
            faq_total += 1
            fp = os.path.join(faq_dir, fn)
            try:
                mtime = datetime.fromtimestamp(os.path.getmtime(fp))
                if (now - mtime).days > 180:
                    faq_expired += 1
            except Exception:
                pass
    print("FAQ_TTL: total=%d expired_180d=%d" % (faq_total, faq_expired))

    # 2) 休眠检测（90 天）
    sleep_total = 0
    sleep_dormant = 0
    if os.path.isdir(approved_dir):
        for root, _, files in os.walk(approved_dir):
            for f in files:
                if not f.endswith(".md"):
                    continue
                sleep_total += 1
                fp = os.path.join(root, f)
                try:
                    mtime = datetime.fromtimestamp(os.path.getmtime(fp))
                    if (now - mtime).days > 90:
                        sleep_dormant += 1
                except Exception:
                    pass
    print("SLEEP_CHECK: total=%d dormant_90d=%d" % (sleep_total, sleep_dormant))
    return {"faq_total": faq_total, "faq_expired": faq_expired,
            "sleep_total": sleep_total, "sleep_dormant": sleep_dormant}

if __name__ == "__main__":
    if "--ttl-check" in sys.argv:
        check_ttl()
    elif "--check-id" in sys.argv:
        check_id_consistency()
    elif "--check-id-progress" in sys.argv:
        check_id_progress()
    else:
        print("Usage: health_check.py --check-id | --check-id-progress | --ttl-check")
