#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Health Probe (L0 自愈入口)
功能：探测 Gateway (127.0.0.1:14918) 健康状态，失败时触发 auto_fix_p0.py
"""

import http.client
import sys
import os
import json
from datetime import datetime

# 配置
GATEWAY_HOST = "127.0.0.1"
GATEWAY_PORT = 14918
HEALTH_ENDPOINT = "/health"
TIMEOUT = 5

def probe():
    """执行健康检查"""
    try:
        conn = http.client.HTTPConnection(GATEWAY_HOST, GATEWAY_PORT, timeout=TIMEOUT)
        conn.request("GET", HEALTH_ENDPOINT)
        resp = conn.getresponse()
        
        if resp.status == 200:
            data = json.loads(resp.read().decode())
            if data.get("ok") is True:
                # 健康：静默退出，或仅记录时间戳
                log_health("OK", data)
                return 0  # 返回 0 表示成功
            else:
                log_health("DEGRADED", data)
                return 1  # 返回 1 表示降级
        else:
            log_health("ERROR", f"HTTP {resp.status}")
            return 1
    except Exception as e:
        log_health("CRITICAL", str(e))
        return 1  # 返回 1 表示严重故障
    finally:
        if 'conn' in locals():
            conn.close()

def log_health(status, message):
    """记录健康状态到日志"""
    log_dir = os.path.join(os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault"), "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "heartbeat.log")
    
    timestamp = datetime.now().isoformat()
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] STATUS={status} MSG={message}\n")

if __name__ == "__main__":
    sys.exit(probe())
