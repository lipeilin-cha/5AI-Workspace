#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Emergency Kill (紧急杀进程) [v2.0]
功能：释放端口 18789，杀死残留 WinClaw 进程
"""

import os, sys, subprocess, json
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "emergency_kill.log")

PORTS = [14918, 18789]  # 主端口 + 通用端口

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def kill_port_netstat(port):
    """通过 netstat + taskkill 释放指定端口"""
    print(f"[EMERGENCY] 释放端口 {port}...")
    try:
        # 查找占用端口的 PID
        result = subprocess.run(
            ["netstat", "-ano"], capture_output=True, text=True, timeout=10
        )
        for line in result.stdout.split("\n"):
            if f":{port}" in line and "LISTENING" in line:
                parts = line.strip().split()
                if parts:
                    pid = parts[-1]
                    print(f"[EMERGENCY] 端口 {port} 被 PID {pid} 占用，执行 taskkill...")
                    subprocess.run(["taskkill", "/F", "/PID", pid],
                                   capture_output=True, timeout=5)
                    log(f"Killed PID {pid} on port {port}")
                    return True
        print(f"[EMERGENCY] 端口 {port} 未被占用")
        return True
    except Exception as e:
        print(f"[EMERGENCY] 释放端口 {port} 失败: {e}")
        log(f"FAILED to kill port {port}: {e}")
        return False

def kill_port_psutil(port):
    """通过 psutil 释放端口（备用）"""
    try:
        import psutil
        for proc in psutil.process_iter(['pid', 'name', 'connections']):
            try:
                for conn in proc.info['connections']:
                    if hasattr(conn, 'laddr') and conn.laddr.port == port:
                        print(f"[EMERGENCY] psutil: 杀死 PID {proc.info['pid']}")
                        proc.kill()
                        log(f"psutil killed PID {proc.info['pid']} on port {port}")
                        return True
            except:
                pass
    except ImportError:
        print("[EMERGENCY] psutil 不可用，使用 netstat 方式")
    return False

def kill_winclaw_processes():
    """杀死所有 WinClaw/OpenClaw 进程"""
    for proc in ["WinClaw.exe", "openclaw.exe", "node.exe"]:
        try:
            subprocess.run(["taskkill", "/F", "/IM", proc, "/T"],
                           capture_output=True, timeout=5)
            log(f"Killed all {proc} processes")
        except:
            pass

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw Emergency Kill")
    parser.add_argument("--port", type=int, default=14918, help="端口号")
    args = parser.parse_args()

    # 同时释放主端口和 18789
    target_ports = [args.port] if args.port != 14918 else PORTS
    for p in target_ports:
        if not kill_port_netstat(p):
            kill_port_psutil(p)

    kill_winclaw_processes()
    print("[EMERGENCY] Cleanup completed.")
