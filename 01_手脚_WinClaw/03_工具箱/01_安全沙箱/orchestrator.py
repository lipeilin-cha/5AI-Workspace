#!/usr/bin/env python3
# orchestrator.py — 跨智能体统一调度入口
# 用法: uv run python D:\5AI-Workspace\tools\orchestrator.py <action> <agent> [payload]
# 所有跨智能体调用必须经此脚本，自动记录 audit.log

import json, sys, os, time
from datetime import datetime

AUDIT_LOG = r"D:\5AI-Workspace\cross_index\audit.log"
WORKSPACE = r"D:\5AI-Workspace"

def audit(action, target, status="pending", duration_ms=0, detail=""):
    """追加 JSON 格式审计日志"""
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "from": "orchestrator",
        "to": target,
        "action": action,
        "status": status,
        "duration_ms": duration_ms,
        "detail": detail
    }
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def spawn_agent(label, task, timeout=45):
    """通过 CLI 调用 sessions_spawn（需在 OpenClaw 聊天中执行）"""
    print(f"[orchestrator] SPAWN → {label}")
    print(f"[orchestrator] task: {task[:100]}...")
    print(f"[orchestrator] timeout: {timeout}s")
    print("[orchestrator] 请在 OpenClaw 对话中执行:")
    print(f"  sessions_spawn(label=\"{label}\", task=\"{task}\", mode=\"run\", context=\"isolated\")")
    return True

def list_agents():
    """列出所有智能体"""
    config_path = os.path.join(
        os.environ["USERPROFILE"],
        r"AppData\Roaming\winclaw\.openclaw\openclaw.json"
    )
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
    
    print("| Agent ID | Name | Enabled | Workspace |")
    print("|----------|------|:------:|------|")
    for a in config["agents"]["list"]:
        enabled = "✅" if a.get("enabled", True) else "❌"
        ws = a.get("workspace", "N/A")
        print(f"| {a['id']} | {a.get('name', a['id'])} | {enabled} | {ws} |")

def health_check():
    """快速健康检查"""
    checks = {}
    
    # 检查 cron 日志
    audit_exists = os.path.exists(AUDIT_LOG)
    checks["audit.log"] = "✅ 存在" if audit_exists else "❌ 缺失"
    
    # 检查各业务库
    for lib in ["合同管理库", "采购管理库", "投标管理库", "经营分析库"]:
        path = os.path.join(WORKSPACE, lib)
        checks[lib] = "✅" if os.path.isdir(path) else "❌"
    
    # 检查 cross_index
    ci = os.path.join(WORKSPACE, "cross_index")
    checks["cross_index"] = "✅" if os.path.isdir(ci) else "❌"
    
    print("\n=== 健康检查 ===")
    for k, v in checks.items():
        print(f"  {v} {k}")
    
    return all("✅" in v for v in checks.values())

def main():
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <action> [args]")
        print("Actions: list | health | spawn <agent> <task>")
        sys.exit(1)
    
    action = sys.argv[1]
    t0 = time.time()
    
    if action == "list":
        audit("list_agents", "all", "success")
        list_agents()
    elif action == "health":
        ok = health_check()
        status = "success" if ok else "fail"
        audit("health_check", "all", status)
    elif action == "spawn":
        if len(sys.argv) < 4:
            print("Usage: python orchestrator.py spawn <agent> <task>")
            sys.exit(1)
        label = sys.argv[2]
        task = sys.argv[3]
        audit("spawn", label, "pending", detail=task)
        spawn_agent(label, task)
    else:
        print(f"Unknown action: {action}")
        sys.exit(1)
    
    elapsed = int((time.time() - t0) * 1000)
    print(f"\n[orchestrator] 耗时: {elapsed}ms")

if __name__ == "__main__":
    main()
