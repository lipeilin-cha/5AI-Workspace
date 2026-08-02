# -*- coding: utf-8 -*-
"""
WinClaw 定时任务注册（Python 版 - 最终方案）
PS 脚本连续 4 版因编码/引号/变量交互失败，改用 Python subprocess
已验证：Python schtasks 调用退出码 0（成功）
用法：管理员 PowerShell 运行 → uv run python tools\register_scheduled_tasks.py
"""
import os, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')

H = r"C:\WinClaw_Vault"
TOOLS = os.path.join(H, "tools")
LOGS = os.path.join(H, "logs", "tasks")

os.makedirs(LOGS, exist_ok=True)

# 任务定义
tasks = [
    # P0 每5分钟
    ("WinClaw-Heartbeat", "health_probe.py", "", "*/5 * * * *", "心跳探针"),
    ("WinClaw-Watchdog", "restore_golden.py", "--watch", "*/5 * * * *", "零空窗守护"),
    # P0 每日
    ("WinClaw-DailyHealth", "full_selfcheck.py", "--quick", "30 8 * * *", "每日健康快照"),
    ("WinClaw-KnowledgeHealth", "knowledge_health_check.py", "", "0 8 * * *", "知识库健康检查"),
    ("WinClaw-Canary", "canary_scorer.py", "", "0 9 * * *", "金丝雀测试"),
    ("WinClaw-Harvest", "trigger_evolution.py", "", "0 18 * * *", "日终收割"),
    ("WinClaw-GitBackup", "backup_git.py", "", "0 23 * * *", "Git自动备份"),
    ("WinClaw-LogCleaner", "log_cleaner.py", "", "30 23 * * *", "日志清理"),
    ("WinClaw-FAQ", "faq_incubator.py", "", "0 2 * * *", "FAQ孵化"),
    # P1 每周
    ("WinClaw-Dream", "dream_processor.py", "", "0 3 * * 0", "梦境提炼"),
    ("WinClaw-RebuildIndex", "rebuild_cross_index.py", "", "0 3 * * 1", "索引重建"),
    ("WinClaw-OrphanTracker", "orphan_node_tracker.py", "", "0 4 * * 1", "孤立节点追踪"),
    ("WinClaw-ConsistencyCheck", "consistency_check.py", "--report", "0 5 * * 1", "一致性校验"),
    # P2 每月
    ("WinClaw-Par2Check", "par2_check.py", "--verify", "0 3 1 * *", "Par2完整性校验"),
    ("WinClaw-FinopsReport", "finops_report.py", "--monthly", "0 4 1 * *", "成本报表"),
    ("WinClaw-MemoryCompress", "memory_compress.py", "", "0 3 28 * *", "记忆压缩"),
    # 手动
    ("WinClaw-EmergencyKill", "emergency_kill.py", "", "manual", "紧急杀进程"),
    ("WinClaw-AutoFixP0", "auto_fix_p0.py", "", "manual", "P0自动修复"),
    ("WinClaw-SafetyCheck", "safety_check.py", "", "manual", "安全沙箱"),
    ("WinClaw-KnowledgeMap", "knowledge_map.py", "", "manual", "知识地图生成"),
    ("WinClaw-IsolationCheck", "isolation_check.py", "", "manual", "隔离舱校验"),
    ("WinClaw-HumanCommitRatio", "human_commit_ratio.py", "", "manual", "人类提交占比"),
    ("WinClaw-HybridSearch", "hybrid_search.py", "", "manual", "混合检索"),
]


def cron_to_schtasks(cron):
    """Cron 表达式 → schtasks 参数"""
    if cron == "manual":
        return None
    parts = cron.split()
    if len(parts) != 5:
        return None
    m, h, d, mo, dow = parts
    if m == "*/5":
        return ["/sc", "minute", "/mo", "5"]
    if d == "*" and mo == "*" and dow == "*":
        return ["/sc", "daily", "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    if d == "*" and mo == "*" and dow != "*":
        dmap = {"0": "SUN", "1": "MON", "2": "TUE", "3": "WED",
                "4": "THU", "5": "FRI", "6": "SAT"}
        dn = dmap.get(dow)
        if not dn:
            return None
        return ["/sc", "weekly", "/d", dn, "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    if d != "*" and mo == "*" and dow == "*":
        return ["/sc", "monthly", "/d", d, "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    if d != "*" and mo != "*" and dow == "*":
        return ["/sc", "monthly", "/d", d, "/m", mo, "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    return None


print()
print("=" * 60)
print("  WinClaw 定时任务注册（Python 版）")
print("=" * 60)
print()

# 清理旧任务
subprocess.run(["schtasks", "/delete", "/tn", "WinClaw-*", "/f"],
               capture_output=True)
print("[清理] 已删除旧 WinClaw 任务")

ok = 0
fail = 0
skip = 0

for name, script, args, cron, desc in tasks:
    script_path = os.path.join(TOOLS, script)
    log_path = os.path.join(LOGS, f"{name}.log")

    if not os.path.exists(script_path):
        print(f"[跳过] {name} (脚本不存在: {script})")
        skip += 1
        continue

    # 命令（不带引号，路径无空格）
    if args:
        tr = f'python {script_path} {args} >> "{log_path}" 2>&1'
    else:
        tr = f'python {script_path} >> "{log_path}" 2>&1'

    # 先删除同名任务（避免冲突导致"拒绝访问"）
    subprocess.run(["schtasks", "/delete", "/tn", name, "/f"], capture_output=True)

    if cron == "manual":
        # schtasks 必须带 /sc，手动任务用 /sc once + 过去时间
        r = subprocess.run(
            ["schtasks", "/create", "/tn", name, "/tr", tr, "/sc", "once", "/st", "00:00", "/sd", "2020-01-01", "/f"],
            capture_output=True, text=True, encoding="gbk", errors="replace"
        )
        if r.returncode == 0:
            print(f"  ✅ {name} ({desc}) - 手动")
            ok += 1
        else:
            print(f"  ❌ {name} ({desc}) - {r.stderr.strip()[:80]}")
            fail += 1
        continue

    trigger = cron_to_schtasks(cron)
    if not trigger:
        print(f"[跳过] {name} (无法解析触发器: {cron})")
        skip += 1
        continue

    cmd = ["schtasks", "/create", "/tn", name, "/tr", tr, "/f"] + trigger
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="gbk", errors="replace")
    if r.returncode == 0:
        print(f"  ✅ {name} ({desc}) - {cron}")
        ok += 1
    else:
        print(f"  ❌ {name} ({desc}) - 退出码 {r.returncode} | {r.stderr.strip()[:80]}")
        fail += 1

print()
print("=" * 60)
print(f"  部署完成: 成功 {ok} | 失败 {fail} | 跳过 {skip}")
print("=" * 60)
print()

# 验证
r = subprocess.run(["schtasks", "/query", "/tn", "WinClaw-*", "/fo", "table"],
                   capture_output=True, text=True, encoding="gbk", errors="replace")
if r.stdout.strip():
    print(r.stdout)
else:
    print("无可查询任务，输出 stderr 诊断:")
    print(r.stderr[:200])
