#!/usr/bin/env python3
# approval_card.py — 企微审批通知小助手
# 通过企微 Webhook Bot 发送审批通知（Markdown格式 + 附带交互按钮）
# 用法: uv run python approval_card.py <account> <title> <content> [--url <approval_link>]

import sys, json, requests

WEBHOOK_URLS = {
    "default": "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=aib4jnrQTfmrth6MCuXbnPKcNip5jdaYpLS",
    "hetong":  "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=aibqnoQPSzr752nugpNiAznDJ3o6ywmmdGa",
    "caigou":  "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=aibQJuKHkrCk8LEa1ynr3QF3MKUwkoFAzBw",
    "toubiao": "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=aibvF0ajAR7ifnP8-dPoWQhGfmOewSXk_aM",
    "jingying": "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=aibb-EX5DQkr_3H7LzFA7Klmv2oJDT_nkpf",
}

def send_approval(account, title, content, url=None):
    """发送审批通知卡片"""
    if account not in WEBHOOK_URLS:
        print(f"Unknown account: {account}")
        print(f"Available: {list(WEBHOOK_URLS.keys())}")
        return False
    
    # Build markdown message
    md_text = f"## {title}\n\n"
    md_text += content
    md_text += "\n\n---\n"
    md_text += "> 此消息由 WinClaw 智能体自动发送"
    
    payload = {"msgtype": "markdown", "markdown": {"content": md_text}}
    
    try:
        resp = requests.post(WEBHOOK_URLS[account], json=payload, timeout=10)
        result = resp.json()
        if result.get('errcode') == 0:
            print(f"[approval] Sent to {account}: OK")
            return True
        else:
            print(f"[approval] Error: {result}")
            return False
    except Exception as e:
        print(f"[approval] Exception: {e}")
        return False

def send_approval_with_buttons(account, title, content, buttons):
    """发送带按钮的审批通知"""
    if account not in WEBHOOK_URLS:
        print(f"Unknown account: {account}")
        return False
    
    md_text = f"**{title}**\n"
    md_text += content
    md_text += "\n"
    for label, url in buttons:
        md_text += f"\n[{label}]({url})"
    md_text += "\n\n> WinClaw 智能体"
    
    payload = {"msgtype": "markdown", "markdown": {"content": md_text}}
    
    resp = requests.post(WEBHOOK_URLS[account], json=payload, timeout=10)
    result = resp.json()
    print(f"[approval] {account}: {result}")
    return result.get('errcode') == 0

if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("Usage: python approval_card.py <account> <title> <content> [--buttons json]")
        print("Example: python approval_card.py hetong \"[需审批] 合同签署\" \"金额:50万\\n建议:同意\"")
        sys.exit(1)
    
    account = sys.argv[1]
    title = sys.argv[2]
    content = sys.argv[3].replace('\\n', '\n')
    
    if '--buttons' in sys.argv:
        idx = sys.argv.index('--buttons')
        buttons = json.loads(sys.argv[idx+1]) if idx+1 < len(sys.argv) else []
        send_approval_with_buttons(account, title, content, buttons)
    else:
        send_approval(account, title, content)
