#!/usr/bin/env python3
"""WinClaw v1.5 - Health Check (系统健康检查)
支持：--check-id / --check-id-progress / --ttl-check / --meta-check

--meta-check（ADR-2026-039 元治理增量）：
  1) NTP 时间偏差检测（法则②时钟防篡改锚点）
  2) 白皮书复审期检查（法则⑩白皮书衰老预警）
"""

import json, os, sys, subprocess, urllib.request, re
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

# ============ ADR-2026-039 元治理常量 ============
# 法则②：NTP 偏差阈值（秒）
NTP_MAX_OFFSET_SEC = 5
# 法则⑩：白皮书复审周期（天）
WHITEPAPER_REVIEW_DAYS = 90
# 法则⑩：治理冻结阈值（天）——逾期超过此天数触发只读冻结提示
WHITEPAPER_FREEZE_DAYS = 180
# 白皮书路径（可配置）
WHITEPAPER_DIR = os.path.join(WINCLAW_HOME, "_approved", "whitepaper")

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


def check_ntp_offset():
    """法则②时钟防篡改锚点：NTP 时间偏差检测（ADR-2026-039）

    通过公网 NTP 服务器（pool.ntp.org）比对本地时间偏差。
    偏差 > 5 秒触发 L2 告警（提示冻结写操作）。
    断网/超时视为 WARN（无法验证），不误报为 CRITICAL。
    """
    import socket, struct, time

    result = {"status": "ok", "offset_sec": None, "server": "pool.ntp.org"}
    try:
        # SNTP 请求（RFC 4330）：48 字节，客户端模式
        import time as _time
        client = datetime.now()  # 仅占位，实际用 time.time() 做 epoch 比对
        ntp_data = b'\x1b' + 47 * b'\x00'
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(5)
        sock.sendto(ntp_data, ("pool.ntp.org", 123))
        data, _ = sock.recvfrom(1024)
        sock.close()
        if len(data) >= 40:
            # 解析 transmit timestamp（offset 32-39 字节）
            import struct as _struct
            t = _struct.unpack("!I", data[40:44])[0]
            ntp_epoch = 2208988800  # 1900-01-01 到 1970-01-01 秒数
            server_time = t - ntp_epoch
            local_time = int(time.time())
            offset = local_time - server_time
            result["offset_sec"] = offset
            if abs(offset) > NTP_MAX_OFFSET_SEC:
                result["status"] = "critical"
                print(f"[META] NTP_OFFSET: {offset:+d}s (threshold {NTP_MAX_OFFSET_SEC}s) -> CRITICAL")
                print("[META] 建议：冻结所有写操作（只读模式）直至人工修复系统时间")
            else:
                print(f"[META] NTP_OFFSET: {offset:+d}s (threshold {NTP_MAX_OFFSET_SEC}s) -> OK")
        else:
            result["status"] = "warn"
            print("[META] NTP_OFFSET: UNKNOWN (short response) -> WARN")
    except Exception as e:
        # 断网/超时：WARN 而非 CRITICAL，避免断网环境误报
        result["status"] = "warn"
        result["error"] = str(e)
        print(f"[META] NTP_OFFSET: UNREACHABLE ({e}) -> WARN (断网环境无法验证)")
    return result


def check_whitepaper_review():
    """法则⑩白皮书衰老预警：复审期检查（ADR-2026-039）

    解析白皮书头部 Frontmatter 的 next_scheduled_review 字段：
    - 逾期 0-180 天：WARN（提示发起复审）
    - 逾期 >180 天：CRITICAL（治理冻结提示，只读模式）
    - 无该字段：WARN（提示补充元数据）
    """
    now = datetime.now()
    found = 0
    overdue_days = None
    worst = "ok"

    if not os.path.isdir(WHITEPAPER_DIR):
        print(f"[META] WHITEPAPER_DIR not found: {WHITEPAPER_DIR} -> WARN")
        return {"status": "warn", "reason": "whitepaper dir missing"}

    # 匹配白皮书主文件（卷零~卷七，文件名含“白皮书”，search 允许数字前缀）
    pattern = re.compile(r"白皮书.*\.md$")
    for fn in os.listdir(WHITEPAPER_DIR):
        if not pattern.search(fn):
            continue
        found += 1
        path = os.path.join(WHITEPAPER_DIR, fn)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                head = fh.read(3000)
            # 优先读 next_scheduled_review；缺失则用 last_updated 兑底
            m = re.search(r"next_scheduled_review:\s*([\d-]+)", head)
            if not m:
                m = re.search(r"last_updated:\s*([\d-]+)", head)
            if not m:
                print(f"[META] REVIEW: {fn} 无 next_scheduled_review/last_updated 字段 -> WARN（建议补充）")
                worst = "warn" if worst == "ok" else worst
                continue
            review_date = datetime.strptime(m.group(1), "%Y-%m-%d")
            days = (now - review_date).days
            if days > WHITEPAPER_FREEZE_DAYS:
                print(f"[META] REVIEW: {fn} 逾期 {days}d > {WHITEPAPER_FREEZE_DAYS}d -> CRITICAL（治理冻结：禁止写入 _approved/）")
                worst = "critical"
            elif days > WHITEPAPER_REVIEW_DAYS:
                print(f"[META] REVIEW: {fn} 距上次更新 {days}d > {WHITEPAPER_REVIEW_DAYS}d -> WARN（建议发起全面复审）")
                worst = "warn" if worst != "critical" else worst
            else:
                print(f"[META] REVIEW: {fn} 距上次更新 {days}d（阈值 {WHITEPAPER_REVIEW_DAYS}d）-> OK")
        except Exception as e:
            print(f"[META] REVIEW: {fn} 解析失败 ({e}) -> WARN")
            worst = "warn" if worst == "ok" else worst

    if found == 0:
        print("[META] REVIEW: 未找到白皮书主文件 -> WARN")
        return {"status": "warn", "reason": "no whitepaper found"}

    return {"status": worst, "checked_files": found}


def check_meta():
    """元治理检查（ADR-2026-039）：NTP 偏差 + 白皮书复审期"""
    print("=== META-GOVERNANCE CHECK (ADR-2026-039) ===")
    ntp = check_ntp_offset()
    review = check_whitepaper_review()
    overall = "ok"
    if ntp["status"] == "critical" or review.get("status") == "critical":
        overall = "critical"
    elif ntp["status"] == "warn" or review.get("status") == "warn":
        overall = "warn"
    print(f"[META] OVERALL: {overall}")
    return {"ntp": ntp, "whitepaper_review": review, "overall": overall}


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
    if "--meta-check" in sys.argv:
        check_meta()
    elif "--ttl-check" in sys.argv:
        check_ttl()
    elif "--check-id" in sys.argv:
        check_id_consistency()
    elif "--check-id-progress" in sys.argv:
        check_id_progress()
    else:
        print("Usage: health_check.py --check-id | --check-id-progress | --ttl-check | --meta-check")
