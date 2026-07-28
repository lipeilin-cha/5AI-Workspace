#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Emergency Kill (紧急杀进程)
功能：释放端口，杀死残留 WinClaw 进程。
"""
import os, sys, subprocess, psutil

def kill_port(port=14918):
    print(f"[EMERGENCY] Killing processes on port {port}...")
    for proc in psutil.process_iter(['pid', 'name', 'connections']):
        try:
            for conn in proc.info['connections']:
                if conn.laddr.port == port:
                    print(f"[EMERGENCY] Killing PID {proc.info['pid']} ({proc.info['name']})")
                    proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

def kill_all_windows():
    print("[EMERGENCY] Killing all WinClaw processes...")
    os.system('taskkill /F /IM WinClaw.exe /T')
    os.system('taskkill /F /IM openclaw.exe /T')

if __name__ == "__main__":
    kill_port(14918)
    kill_all_windows()
    print("[EMERGENCY] Cleanup attempted.")
