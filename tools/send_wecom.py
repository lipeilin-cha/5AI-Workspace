#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Send WeCom (企业微信通知)
功能：发送告警到企业微信群机器人。
"""
import os, sys, json, urllib.request

def send(msg, webhook_url=None):
    if not webhook_url:
        webhook_url = os.environ.get("WINCLAW_WECHAT_WEBHOOK")
    if not webhook_url:
        print("[WECHAT] No webhook URL configured.")
        return False
    
    payload = json.dumps({"msgtype": "text", "text": {"content": msg}}).encode("utf-8")
    req = urllib.request.Request(webhook_url, data=payload, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=5)
        print("[WECHAT] Message sent.")
        return True
    except Exception as e:
        print(f"[WECHAT] Failed: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        send(" ".join(sys.argv[1:]))
    else:
        send("WinClaw Alert: Test message from send_wecom.py")
