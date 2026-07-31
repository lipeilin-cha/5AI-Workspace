#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Health Probe (L0 自愈入口) [v2.0]
功能：探测 Gateway (127.0.0.1:14918) 健康状态
含：check_gateway / check_disk / check_config / MAX_FAIL / 自动重启
"""

import http.client
import sys, os, json, subprocess, hashlib
from datetime import datetime

# ─── 配置 ───
GATEWAY_HOST = "127.0.0.1"
GATEWAY_PORT = 14918
HEALTH_ENDPOINT = "/health"
TIMEOUT = 5
MAX_FAIL = 3           # 条款 §5.3.1-4
DISK_WARN_PCT = 20     # 磁盘可用空间 <20% 告警
WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "heartbeat.log")
FAIL_COUNTER = os.path.join(WINCLAW_HOME, "cross_index", "health_fail_count.json")

# ─── 检测函数 ───

def check_gateway():
    """检查 Gateway 可达性"""
    try:
        conn = http.client.HTTPConnection(GATEWAY_HOST, GATEWAY_PORT, timeout=TIMEOUT)
        conn.request("GET", HEALTH_ENDPOINT)
        resp = conn.getresponse()
        if resp.status == 200:
            data = json.loads(resp.read().decode())
            if data.get("ok") is True:
                return (True, "Gateway 健康")
            return (False, f"Gateway 降级: {data}")
        return (False, f"HTTP {resp.status}")
    except Exception as e:
        return (False, f"Gateway 不可达: {e}")
    finally:
        if 'conn' in locals(): conn.close()

def check_disk():
    """检查磁盘可用空间"""
    try:
        import shutil
        usage = shutil.disk_usage(WINCLAW_HOME)
        free_pct = (usage.free / usage.total) * 100
        if free_pct < DISK_WARN_PCT:
            return (False, f"磁盘空间不足: 可用 {free_pct:.1f}% (阈值 {DISK_WARN_PCT}%)")
        return (True, f"磁盘正常: 可用 {free_pct:.1f}%")
    except Exception as e:
        return (False, f"磁盘检查失败: {e}")

def check_config():
    """检查配置完整性（与黄金基线对比 SHA256）"""
    golden = os.path.join(WINCLAW_HOME, "_备份恢复", "openclaw.golden.json")
    # 多候选路径：cron/隔离上下文 APPDATA 可能为空，回退到 Vault 根部署副本
    candidates = [
        os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json"),
        os.path.join(WINCLAW_HOME, "openclaw.json"),
        r"C:\Users\lipeilin\AppData\Roaming\winclaw\.openclaw\openclaw.json",
    ]
    config_path = None
    for c in candidates:
        if c and os.path.exists(c):
            config_path = c
            break
    if config_path is None:
        return (False, "openclaw.json not found (checked %d candidates)" % len(candidates))
    try:
        with open(config_path, "rb") as f:
            current_hash = hashlib.sha256(f.read()).hexdigest()
        if os.path.exists(golden):
            with open(golden, "rb") as f:
                golden_hash = hashlib.sha256(f.read()).hexdigest()
            if current_hash == golden_hash:
                return (True, "配置与黄金基线一致")
            else:
                return (False, "配置与黄金基线不一致!")
        return (True, f"当前配置 SHA256: {current_hash[:16]}...")
    except Exception as e:
        return (False, f"配置检查失败: {e}")

def gateway_restart():
    """尝试重启 Gateway（L0 自动恢复）"""
    try:
        subprocess.run(["gateway", "restart"], capture_output=True, timeout=30)
        return True
    except:
        try:
            subprocess.run(["openclaw", "gateway", "restart"], capture_output=True, timeout=30)
            return True
        except:
            return False

def load_fail_count():
    if os.path.exists(FAIL_COUNTER):
        with open(FAIL_COUNTER, "r") as f:
            return json.load(f).get("count", 0)
    return 0

def save_fail_count(count):
    os.makedirs(os.path.dirname(FAIL_COUNTER), exist_ok=True)
    with open(FAIL_COUNTER, "w") as f:
        json.dump({"count": count, "updated_at": datetime.now().isoformat()}, f)

def log_health(status, detail=""):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] STATUS={status} {detail}\n")

def probe():
    """全量健康探针"""
    results = {
        "gateway": check_gateway(),
        "disk": check_disk(),
        "config": check_config(),
    }
    all_ok = all(r[0] for r in results.values())

    for name, (ok, msg) in results.items():
        log_health("OK" if ok else "FAIL", f"{name}: {msg}")

    if not all_ok:
        fail_count = load_fail_count() + 1
        save_fail_count(fail_count)
        log_health("FAIL", f"连续失败次数: {fail_count}/{MAX_FAIL}")
        if fail_count >= MAX_FAIL:
            log_health("L1_TRIGGER", f"连续 {MAX_FAIL} 次失败，触发 L1 自愈")
            if not results["gateway"][0]:
                if gateway_restart():
                    log_health("AUTO_FIX", "Gateway 重启成功")
        return 1
    else:
        save_fail_count(0)
        return 0

if __name__ == "__main__":
    sys.exit(probe())
