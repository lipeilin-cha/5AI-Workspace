#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
metrics_exporter.py - WinClaw 可观测性指标导出器 (2026-08-01)
技术债 #8（§5.6.1-1）：Prometheus 文本格式指标导出
- 输出 /metrics 文本格式（无需外部依赖）
- 指标：健康探针、审计、进程、知识库、影子运行时
用法：
    python metrics_exporter.py              # 输出全部指标（Prometheus 文本格式）
    python metrics_exporter.py --health     # 仅健康探针指标
"""
import os, json, re, subprocess
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

def _safe_count(path, pattern=None):
    if not os.path.exists(path):
        return 0
    n = 0
    try:
        if os.path.isdir(path):
            for root, _, files in os.walk(path):
                for f in files:
                    if pattern is None or f.endswith(pattern):
                        n += 1
        else:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                n = sum(1 for _ in fh)
    except Exception:
        pass
    return n

def _read_first(path, n=5):
    lines = []
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.readlines()[:n]
        except Exception:
            pass
    return "".join(lines)

def emit_health():
    """健康探针指标（health_probe 心跳）"""
    hp_log = os.path.join(VAULT, "logs", "health_probe.log")
    hb_log = os.path.join(VAULT, "logs", "heartbeat.log")
    print("# HELP winclaw_health_probe_log_bytes 健康探针日志大小")
    print("# TYPE winclaw_health_probe_log_bytes gauge")
    print("winclaw_health_probe_log_bytes %d" % os.path.getsize(hp_log) if os.path.exists(hp_log) else "winclaw_health_probe_log_bytes 0")
    print("# HELP winclaw_heartbeat_lines 心跳日志行数")
    print("# TYPE winclaw_heartbeat_lines gauge")
    print("winclaw_heartbeat_lines %d" % _safe_count(hb_log))

def emit_audit():
    """审计指标"""
    audit = os.path.join(VAULT, "03_共享中枢", "00_系统状态", "audit.log")
    n = _safe_count(audit)
    print("# HELP winclaw_audit_lines 审计日志行数")
    print("# TYPE winclaw_audit_lines gauge")
    print("winclaw_audit_lines %d" % n)

def emit_knowledge():
    """知识库指标"""
    approved = os.path.join(VAULT, "_approved")
    n_md = _safe_count(approved, ".md")
    print("# HELP winclaw_knowledge_md_files _approved 知识文件数")
    print("# TYPE winclaw_knowledge_md_files gauge")
    print("winclaw_knowledge_md_files %d" % n_md)

def emit_shadow():
    """影子运行时指标（shadow_agent.py status 输出解析）"""
    try:
        r = subprocess.run(["python", os.path.join(VAULT, "tools", "shadow_agent.py"), "status"],
                           capture_output=True, text=True, timeout=15)
        out = r.stdout or ""
        m = re.search(r"SHADOWS=(\d+)", out)
        n = int(m.group(1)) if m else 0
    except Exception:
        n = 0
    print("# HELP winclaw_shadow_agents 影子 Agent 实例数")
    print("# TYPE winclaw_shadow_agents gauge")
    print("winclaw_shadow_agents %d" % n)

def emit_process():
    """进程指标（WinClaw 相关进程数）"""
    try:
        r = subprocess.run(["tasklist"], capture_output=True, text=True, timeout=10)
        n = sum(1 for ln in (r.stdout or "").splitlines() if "WinClaw" in ln or "openclaw" in ln)
    except Exception:
        n = 0
    print("# HELP winclaw_processes WinClaw 相关进程数")
    print("# TYPE winclaw_processes gauge")
    print("winclaw_processes %d" % n)

def main():
    import argparse
    parser = argparse.ArgumentParser(description="可观测性指标导出器（Prometheus 文本格式）")
    parser.add_argument("--health", action="store_true", help="仅健康探针指标")
    args = parser.parse_args()

    print("# WinClaw Metrics Exporter (Prometheus text format)")
    print("# generated: %s" % datetime.now().isoformat())
    if args.health:
        emit_health()
        return
    emit_health()
    emit_audit()
    emit_knowledge()
    emit_shadow()
    emit_process()

if __name__ == "__main__":
    main()
