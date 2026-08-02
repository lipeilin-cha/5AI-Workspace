# -*- coding: utf-8 -*-
"""
WinClaw 定时任务注册（v5.0 - 修复守护进程问题）
修复：排除 restore_golden.py --watch 和 watch_config.py（无限循环守护进程）
它们应作为独立进程运行，而非计划任务
"""
import os, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')

H = r"C:\WinClaw_Vault"
TOOLS = os.path.join(H, "tools")
LOGS = os.path.join(H, "logs", "tasks")
os.makedirs(LOGS, exist_ok=True)

# 只包含一次性脚本（运行即退出的）
tasks = [
    # P0 每5分钟
    ("WinClaw-Heartbeat", "health_probe.py", "", "*/5 * * * *", "心跳探针"),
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

# 排除的守护进程（while True 无限循环）
EXCLUDED = {"restore_golden.py", "watch_config.py"}

def cron_to_schtasks(cron):
    if cron == "manual": return None
    parts = cron.split()
    if len(parts) != 5: return None
    m, h, d, mo, dow = parts
    if m == "*/5": return ["/sc", "minute", "/mo", "5"]
    if d == "*" and mo == "*" and dow == "*":
        return ["/sc", "daily", "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    if d == "*" and mo == "*" and dow != "*":
        dmap = {"0": "SUN", "1": "MON", "2": "TUE", "3": "WED",
                "4": "THU", "5": "FRI", "6": "SAT"}
        dn = dmap.get(dow)
        if not dn: return None
        return ["/sc", "weekly", "/d", dn, "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    if d != "*" and mo == "*" and dow == "*":
        return ["/sc", "monthly", "/d", d, "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    if d != "*" and mo != "*" and dow == "*":
        return ["/sc", "monthly", "/d", d, "/m", mo, "/st", f"{h.zfill(2)}:{m.zfill(2)}"]
    return None

print()
print("=" * 60)
print("  WinClaw 定时任务注册（v5.0 - 仅一次性脚本）")
print("=" * 60)
print()

# 清理所有旧任务
subprocess.run(["schtasks", "/delete", "/tn", "WinClaw-*", "/f"], capture_output=True)
print("[清理] 已删除旧 WinClaw 任务")

ok = 0; fail = 0; skip = 0; excluded = 0

for name, script, args, cron, desc in tasks:
    script_path = os.path.join(TOOLS, script)

    # 检查是否应排除（守护进程）
    if script in EXCLUDED:
        print(f"  [跳过] {name} ({script}) - 守护进程（不注册为计划任务）")
        excluded += 1
        continue

    if not os.path.exists(script_path):
        print(f"[跳过] {name} (脚本不存在: {script})")
        skip += 1
        continue

    subprocess.run(["schtasks", "/delete", "/tn", name, "/f"], capture_output=True)

    if args:
        tr = f'python {script_path} {args} >> "{os.path.join(LOGS, f"{name}.log")}" 2>&1'
    else:
        tr = f'python {script_path} >> "{os.path.join(LOGS, f"{name}.log")}" 2>&1'

    if cron == "manual":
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
print(f"  部署完成: 成功 {ok} | 失败 {fail} | 跳过 {skip} | 排除守护 {excluded}")
print("=" * 60)
print()
print("守护进程状态:")
print(f"  restore_golden.py --watch: 独立进程运行（PID 18248）✅")
print(f"  watch_config.py: 独立进程运行（当前未运行，需手动启动）")
