# auto_fetch_regulations.py — 自动拉取最新法规

import os, json, re
from datetime import datetime, timedelta

TARGET_DIR = r"D:\5AI-Workspace\采购管理库\05_制度法规"

def main():
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 检查最近更新
    latest = None
    for root, dirs, files in os.walk(TARGET_DIR):
        for f in files:
            if f.endswith(('.docx','.pdf','.md')):
                fp = os.path.join(root, f)
                mtime = datetime.fromtimestamp(os.path.getmtime(fp))
                if latest is None or mtime > latest:
                    latest = mtime
    
    days_since = (datetime.now() - latest).days if latest else 999
    
    print(f"制度法规最后更新: {latest.strftime('%Y-%m-%d') if latest else 'never'}")
    print(f"距今天数: {days_since}")
    
    # 超过 30 天建议更新
    if days_since > 30:
        print("⚠️ 建议更新制度法规库（> 30 天未更新）")
    
    # 生成检查报告
    report = os.path.join(TARGET_DIR, f"法规更新检查_{today}.md")
    with open(report, 'w', encoding='utf-8') as f:
        f.write(f"# 法规更新检查 — {today}\n\n")
        f.write(f"- 最后更新: {latest.strftime('%Y-%m-%d') if latest else 'N/A'}\n")
        f.write(f"- 距今天数: {days_since}\n")
        f.write(f"- 建议: {'更新' if days_since > 30 else '无需更新'}\n")
    
    print(f"报告: {report}")

if __name__ == '__main__':
    main()
