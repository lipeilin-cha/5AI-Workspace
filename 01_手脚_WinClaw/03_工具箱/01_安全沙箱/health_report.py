# health_report.py — 企微健康回报脚本

import json, os, sys
from datetime import datetime, timedelta

def check_heartbeat(agent_name):
    """Check if agent heartbeat log is fresh"""
    mem_dir = f"D:/4bendiku/{agent_name}/memory"
    if not os.path.exists(mem_dir):
        return "NO_DIR"
    md_files = [f for f in os.listdir(mem_dir) if f.endswith('.md') and not f.startswith('archive')]
    if not md_files:
        return "NO_LOGS"
    latest = max(md_files)
    latest_path = os.path.join(mem_dir, latest)
    mtime = datetime.fromtimestamp(os.path.getmtime(latest_path))
    hours_ago = (datetime.now() - mtime).total_seconds() / 3600
    if hours_ago > 24:
        return f"STALE_{hours_ago:.0f}h"
    return f"OK_{hours_ago:.1f}h"

def check_cron():
    """Check cron job status"""
    cron_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\cron\jobs.json"
    try:
        with open(cron_path, encoding='utf-8') as f:
            jobs = json.load(f)['jobs']
        enabled = [j for j in jobs if j.get('enabled')]
        with_errors = [j for j in jobs if j.get('state',{}).get('consecutiveErrors',0) > 0]
        return len(enabled), len(with_errors)
    except:
        return 0, 0

def main():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # Heartbeat checks
    agents = {
        '合同管理库': 'contract',
        '采购管理库': 'purchase',
        '投标管理库': 'bid',
        '经营分析库': 'analysis',
    }
    
    hb_status = {}
    for label, agent_id in agents.items():
        status = check_heartbeat(label)
        hb_status[agent_id] = status
    
    # Cron
    cron_enabled, cron_errors = check_cron()
    
    # Disk
    import shutil
    disk = shutil.disk_usage("D:/")
    free_gb = disk.free / (1024**3)
    
    # Generate report
    lines = [f"## 🫀 系统健康回报 — {now}", ""]
    
    # Heartbeat
    lines.append("### 智能体心跳")
    all_ok = True
    for agent_id, status in hb_status.items():
        icon = "✅" if status.startswith("OK") else "⚠️"
        if not status.startswith("OK"):
            all_ok = False
        lines.append(f"- {icon} **{agent_id}**: {status}")
    
    # Cron
    lines.append("")
    lines.append("### Cron 状态")
    lines.append(f"- 启用: {cron_enabled}/14")
    if cron_errors > 0:
        lines.append(f"- ⚠️ 错误: {cron_errors} 个 job")
        all_ok = False
    else:
        lines.append("- ✅ 无错误")
    
    # Disk
    lines.append("")
    lines.append("### 磁盘")
    disk_icon = "✅" if free_gb > 5 else "🔴"
    if free_gb <= 5:
        all_ok = False
    lines.append(f"- {disk_icon} D盘剩余: {free_gb:.1f}GB")
    
    # Summary
    lines.append("")
    if all_ok:
        lines.append("### ✅ 系统正常无异常")
    else:
        lines.append("### ⚠️ 存在异常，请检查上述标记项")
    
    report = "\n".join(lines)
    
    # Save
    report_path = "D:/4bendiku/cross_index/health_report.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(report)
    print(f"\nSaved to: {report_path}")
    
    # For WeCom notification: return status code
    if not all_ok:
        sys.exit(1)

if __name__ == '__main__':
    main()
