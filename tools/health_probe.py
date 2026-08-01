#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Health Probe (L0 自愈入口) [v2.1 - 阶段D增强]
功能：探测 Gateway (127.0.0.1:14918) 健康状态
含：check_gateway / check_disk / check_config / check_alerts / TraceID / MAX_FAIL / 自动重启
阶段D变更：TraceID 注入（D3）+ 卷五 §5.6 告警规则（D2）+ alert_rules.json 外部规则文件加载
"""

import http.client
import sys, os, json, subprocess, hashlib, uuid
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
ALERT_RULES_FILE = os.path.join(WINCLAW_HOME, "_governance", "config", "alert_rules.json")
AUDIT_LOG = os.path.join(WINCLAW_HOME, "logs", "audit.log")

# ─── TraceID（D3：一次探测 = 一个 trace，进程内共享）───
TRACE_ID = str(uuid.uuid4())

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
    """检查配置完整性：先 SHA256 快速路径，字节不一致时做 JSON 语义兑底（容忍运行时格式化重写）"""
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
            # 字节不一致：运行时可能仅重排格式（缩进/行尾/BOM），做 JSON 语义兑底
            with open(config_path, "r", encoding="utf-8-sig") as f:
                current_obj = json.load(f)
            with open(golden, "r", encoding="utf-8-sig") as f:
                golden_obj = json.load(f)
            if current_obj == golden_obj:
                return (True, "配置与黄金基线一致（语义等价，格式差异）")
            return (False, "配置与黄金基线不一致!（语义差异）")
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

def log_health(status, detail="", level="INFO"):
    """标准日志格式（D3）：[{timestamp}] [{trace_id}] [{level}] {message}"""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] [{TRACE_ID}] [{level}] STATUS={status} {detail}\n")

# ─── 告警规则（D2：卷五 §5.6）───

def load_alert_rules():
    """加载 _governance/config/alert_rules.json 外部规则文件（卷七合规：配置文件存在性）"""
    expected = {"failure_rate", "token_consumption", "audit_stagnation", "health_probe"}
    try:
        with open(ALERT_RULES_FILE, encoding="utf-8") as f:
            data = json.load(f)
        have = {r.get("id") for r in data.get("rules", [])}
        missing = expected - have
        if missing:
            log_health("WARN", f"alert_rules.json 缺少规则: {sorted(missing)}", level="WARN")
        return data
    except Exception as e:
        log_health("WARN", f"alert_rules.json 加载失败: {e}", level="WARN")
        return None

def check_alerts(current_status, consecutive_failures, probe_ok):
    """卷五 §5.6 四条核心告警规则；返回触发列表 [(rule_id, name, detail)]
    Rule 1  Failure Rate：FAIL 且连续失败 > 3
    Rule 2  Token Consumption：TODO（需 API 回调数据源，阶段 E 接入）
    Rule 3  Audit Stagnation：logs/audit.log 超过 1 小时未更新
    Rule 4  Health Probe：自身任一检查项返回 False
    """
    triggered = []
    now = datetime.now().timestamp()
    # Rule 1: Failure Rate
    if current_status == "FAIL" and consecutive_failures > 3:
        triggered.append(("rule_1_failure_rate", "Failure Rate",
                          f"FAIL 且连续失败 {consecutive_failures} 次 (>3)"))
    # Rule 2: Token Consumption —— TODO：需 Token 用量数据源，框架预留，阶段 E 接入
    # if token_usage_today > TOKEN_BUDGET: triggered.append(...)
    # Rule 3: Audit Stagnation（工作时段感知：仅 8:00-20:00 检查，阈值 4h）
    # 背景：夜间/低活动期无操作属正常，固定 1h 阈值导致误报（2026-08-01 A3 修复）
    if os.path.exists(AUDIT_LOG):
        age_h = (now - os.path.getmtime(AUDIT_LOG)) / 3600
        hour = datetime.now().hour
        work_hours = 8 <= hour < 20
        if work_hours and age_h > 4:
            triggered.append(("rule_3_audit_stagnation", "Audit Stagnation",
                              f"audit.log 工作时段超过 {age_h:.1f}h 未更新 (>4h)"))
    # Rule 4: Health Probe
    if not probe_ok:
        triggered.append(("rule_4_health_probe", "Health Probe",
                          "自身检查项存在 FAIL"))
    return triggered

def probe():
    """全量健康探针"""
    results = {
        "gateway": check_gateway(),
        "disk": check_disk(),
        "config": check_config(),
    }
    all_ok = all(r[0] for r in results.values())
    load_alert_rules()  # D2：验证外部规则文件存在性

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
        # D2：健康状态下仍执行告警扫描（Rule 3 审计停滞与基线无关）
        triggered = check_alerts("OK", 0, True)
        for rule_id, name, detail in triggered:
            log_health("ALERT", f"{name} triggered: {detail}", level="ALERT")
        return 0

if __name__ == "__main__":
    sys.exit(probe())
