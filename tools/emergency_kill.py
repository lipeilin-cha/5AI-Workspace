#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v2.0 - Emergency Kill（紧急杀进程 + 有序终止）[v3.0, ADR-038]

ADR-038 Step 2 变更：
- 终止顺序严格遵循：Gateway → watch_config → restore_golden → WinClaw主进程
- 每终止一个进程 sleep 2 秒确认
- restore_golden 无法终止 → 记录 FATAL 并退出
- 保留 --dry-run / --yes / --port 参数
"""

import os, sys, subprocess, time, argparse
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "emergency_kill.log")

PORTS = [14918, 18789]  # 主端口 + 历史端口

def log(msg, level="INFO"):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] [{level}] {msg}\n")
    print(f"[EMERGENCY] [{level}] {msg}")


# ─── ADR-038: 进程终止顺序 ───
KILL_ORDER = [
    # (显示名称, 识别关键字, 是否强制确认消失)
    ("Gateway/OpenClaw",     "openclaw",     True),
    ("watch_config.py",      "watch_config", True),
    ("restore_golden.py",    "restore_golden", True),
    ("WinClaw 主进程",       "WinClaw.exe",  False),
    ("残留 node 进程",       "node.exe",     False),
]


def find_process_by_keyword(keyword, name_filter=None):
    """通过 wmic 查找进程 PID 列表"""
    try:
        if name_filter:
            result = subprocess.run(
                ["wmic", "process", "where", f"name='{name_filter}'", "get", "ProcessId,CommandLine"],
                capture_output=True, text=True, timeout=10
            )
        else:
            result = subprocess.run(
                ["wmic", "process", "get", "ProcessId,CommandLine"],
                capture_output=True, text=True, timeout=10
            )
        pids = []
        for line in result.stdout.split("\n"):
            if keyword.lower() in line.lower():
                parts = line.strip().split()
                for p in parts:
                    if p.isdigit():
                        pids.append(int(p))
        return list(set(pids))
    except Exception as e:
        log(f"查找进程失败 ({keyword}): {e}", "ERROR")
        return []


def pid_still_alive(pid):
    """检查 PID 是否仍存活"""
    try:
        result = subprocess.run(
            ["tasklist", "/FI", f"PID eq {pid}", "/NH"],
            capture_output=True, text=True, timeout=5
        )
        return str(pid) in result.stdout
    except Exception:
        return False


def kill_pid(pid, force=True):
    """终止单个 PID"""
    try:
        flag = "/F" if force else ""
        subprocess.run(["taskkill", flag, "/PID", str(pid)],
                       capture_output=True, timeout=10)
        return True
    except Exception as e:
        log(f"终止 PID {pid} 失败: {e}", "ERROR")
        return False


def kill_by_keyword(keyword, name_filter=None):
    """按关键字批量杀进程"""
    pids = find_process_by_keyword(keyword, name_filter)
    for pid in pids:
        kill_pid(pid)
    return pids


def kill_port_netstat(port):
    """通过 netstat + taskkill 释放指定端口"""
    log(f"释放端口 {port}...", "INFO")
    try:
        result = subprocess.run(
            ["netstat", "-ano"], capture_output=True, text=True, timeout=10
        )
        for line in result.stdout.split("\n"):
            if f":{port}" in line and "LISTENING" in line:
                parts = line.strip().split()
                if parts:
                    pid = parts[-1]
                    log(f"端口 {port} 被 PID {pid} 占用", "INFO")
                    subprocess.run(["taskkill", "/F", "/PID", pid],
                                   capture_output=True, timeout=5)
                    log(f"已终止 PID {pid} (端口 {port})", "INFO")
                    return True
        log(f"端口 {port} 未被占用", "INFO")
        return True
    except Exception as e:
        log(f"释放端口 {port} 失败: {e}", "ERROR")
        return False


# ─── ADR-038: 有序终止主流程 ───
def ordered_kill(dry_run=False):
    """
    按顺序终止进程：
    Gateway → watch_config → restore_golden → WinClaw主进程 → node残留
    每步 sleep 2 确认
    """
    if dry_run:
        log("===== DRY-RUN: 预览终止动作（未执行）=====", "WARN")
        for idx, (name, keyword, must_confirm) in enumerate(KILL_ORDER, 1):
            name_filter = keyword if keyword.endswith(".exe") or keyword.endswith(".py") else None
            pids = find_process_by_keyword(keyword, name_filter)
            if pids:
                log(f"  [{idx}] {name}: 将终止 PID {pids}", "DRY-RUN")
            else:
                log(f"  [{idx}] {name}: 未找到运行实例", "DRY-RUN")
        log("===== DRY-RUN 完成。加 --yes 执行实际终止 =====", "WARN")
        return

    log("===== 开始有序终止 =====", "WARN")

    for idx, (name, keyword, must_confirm) in enumerate(KILL_ORDER, 1):
        name_filter = keyword if (keyword.endswith(".exe") or keyword.endswith(".py")) else None
        pids = find_process_by_keyword(keyword, name_filter)

        if not pids:
            log(f"[{idx}/{len(KILL_ORDER)}] {name}: 未找到运行实例，跳过", "INFO")
            continue

        log(f"[{idx}/{len(KILL_ORDER)}] {name}: 发现 PID {pids}", "INFO")

        # 终止
        for pid in pids:
            kill_pid(pid, force=True)

        # ADR-038: 等待并确认消失
        time.sleep(2)
        still_alive = [pid for pid in pids if pid_still_alive(pid)]

        if still_alive:
            if must_confirm:
                if name == "restore_golden.py":
                    log(f"FATAL: restore_golden.py 无法终止！剩余 PID {still_alive}。"
                        f"终止链中断，退出。", "FATAL")
                    # 不再继续终止后续进程
                    return False
                else:
                    log(f"警告: {name} 仍存活 PID {still_alive}，尝试二次终止...", "WARN")
                    for pid in still_alive:
                        kill_pid(pid, force=True)
                    time.sleep(2)
                    still_alive2 = [pid for pid in still_alive if pid_still_alive(pid)]
                    if still_alive2:
                        log(f"二次终止后 {name} 仍存活 PID {still_alive2}", "ERROR")
            else:
                log(f"{name} 部分进程未终止: PID {still_alive}（非关键，继续）", "WARN")
        else:
            log(f"{name}: 已全部终止 ✓", "INFO")

    # 最后释放端口
    for port in PORTS:
        kill_port_netstat(port)

    log("===== 有序终止完成 =====", "INFO")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WinClaw v2.0 Emergency Kill（ADR-038 有序终止版）")
    parser.add_argument("--port", type=int, default=14918, help="端口号")
    parser.add_argument("--yes", action="store_true", help="跳过确认直接执行（需显式声明）")
    parser.add_argument("--dry-run", action="store_true", help="仅预览将执行的终止动作，不实际执行")
    args = parser.parse_args()

    # ─── 确认机制 ───
    print("[EMERGENCY] !! 即将执行有序终止！")
    print("[EMERGENCY] 终止顺序: Gateway -> watch_config -> restore_golden -> WinClaw -> node")

    if args.dry_run:
        ordered_kill(dry_run=True)
        sys.exit(0)

    if not args.yes:
        print("[EMERGENCY] [X] 已阻止：未确认！")
        print("  应急终止是危险操作。")
        print("  确认执行请加 --yes；仅预览请用 --dry-run。")
        log("KILL BLOCKED: no confirmation (--yes missing)", "WARN")
        sys.exit(1)

    print("[EMERGENCY] [OK] 已确认，执行有序终止...")
    log("KILL CONFIRMED: --yes provided", "INFO")

    success = ordered_kill(dry_run=False)
    print(f"[EMERGENCY] {'Cleanup completed.' if success else '终止不完整，请检查日志。'}")
