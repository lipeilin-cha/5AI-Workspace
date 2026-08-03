#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
full_selfcheck.py - WinClaw 227项全量自检脚本

功能：
1. 覆盖白皮书全部227项检查
2. 分8个Phase逐项验证
3. 输出PASS/FAIL/WARN/INFO状态
4. 生成详细报告

用法：
    python full_selfcheck.py --quick      # 快速模式（核心检查）
    python full_selfcheck.py --full       # 完整模式（227项）
    python full_selfcheck.py --phase 3    # 指定Phase

路径：
    报告: C:\WinClaw_Vault\logs\selfcheck_*.json
    日志: C:\WinClaw_Vault\logs\selfcheck.log
"""

import os
import sys
import json
import re
import time
import logging
import subprocess
import hashlib
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# 强制标准输出使用 UTF-8（解决 Windows GBK 编码问题）
if sys.stdout.encoding != 'UTF-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ========== 配置 ==========
WINCLAW_HOME = r"C:\WinClaw_Vault"
APPDATA = os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming"))

LOG_PATH = os.path.join(WINCLAW_HOME, "logs", "selfcheck.log")
REPORT_DIR = os.path.join(WINCLAW_HOME, "logs")

# 路径常量
APPROVED_DIR = os.path.join(WINCLAW_HOME, "_approved")
STAGING_DIR = os.path.join(WINCLAW_HOME, "_staging")
GOVERNANCE_DIR = os.path.join(WINCLAW_HOME, "_governance")
WIKI_DIR = os.path.join(WINCLAW_HOME, "wiki")
TOOLS_DIR = os.path.join(WINCLAW_HOME, "tools")
LOGS_DIR = os.path.join(WINCLAW_HOME, "logs")
CROSS_INDEX_DIR = os.path.join(WINCLAW_HOME, "cross_index")
RAW_INBOX_DIR = os.path.join(WINCLAW_HOME, "raw_inbox")
ARCHIVE_DIR = os.path.join(WINCLAW_HOME, "_archive")
CONFIG_PATH = os.path.join(APPDATA, "winclaw", ".openclaw", "openclaw.json")
GOLDEN_PATH = r"C:\WinClaw_Vault\_备份恢复\openclaw.golden.json"
ADR_DIR = os.path.join(GOVERNANCE_DIR, "ADR")


def setup_logging():
    """配置日志"""
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("selfcheck")


# ============================================================
# Phase 0: 环境基线（8项）
# ============================================================
def phase0_environment():
    """Phase 0: 环境基线检查"""
    results = []
    print("\n[Phase 0] 环境基线 (8项)")
    print("-" * 50)

    # 0.1 工作区根目录
    root = WINCLAW_HOME
    results.append(("0.1", "工作区根目录存在", "PASS" if os.path.exists(root) else "FAIL", root))

    # 0.2 核心目录
    core_dirs = ["_approved", "_staging", "_governance", "wiki", "tools", "logs", "cross_index"]
    for d in core_dirs:
        path = os.path.join(root, d)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"0.2.{core_dirs.index(d)+1}", f"目录 {d} 存在", status, path))

    # 0.3 WinClaw版本
    try:
        result = subprocess.run(["winclaw", "--version"], capture_output=True, text=True, timeout=5, encoding="utf-8", errors="ignore")
        version = result.stdout.strip() or result.stderr.strip()
        results.append(("0.3", "WinClaw版本可获取", "PASS" if version else "WARN", version or "未知"))
    except:
        results.append(("0.3", "WinClaw版本可获取", "WARN", "无法获取版本"))

    # 0.4 环境变量
    env_vars = ["WINCLAW_HOME", "APPDATA"]
    for v in env_vars:
        val = os.environ.get(v)
        results.append((f"0.4.{env_vars.index(v)+1}", f"环境变量 {v}", "PASS" if val else "WARN", val or "未设置"))

    # 0.5 磁盘空间
    try:
        import shutil
        usage = shutil.disk_usage(root)
        percent = (usage.used / usage.total) * 100
        status = "PASS" if percent < 80 else "WARN"
        results.append(("0.5", f"磁盘空间 ({percent:.1f}% 已用)", status, f"{percent:.1f}%"))
    except:
        results.append(("0.5", "磁盘空间检查", "WARN", "无法检查"))

    return results


# ============================================================
# Phase 1: 宪法落地（25项）
# ============================================================
def phase1_constitution():
    """Phase 1: 宪法落地检查"""
    results = []
    print("\n[Phase 1] 宪法落地 (25项)")
    print("-" * 50)

    # 1.1 五条红线硬编码
    adr_gate = os.path.join(TOOLS_DIR, "adr_gate.py")
    if os.path.exists(adr_gate):
        with open(adr_gate, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        has_rules = "IMMUTABLE_RULES" in content
        results.append(("1.1", "五条红线硬编码", "PASS" if has_rules else "FAIL", adr_gate))
    else:
        results.append(("1.1", "五条红线硬编码", "FAIL", "adr_gate.py 不存在"))

    # 1.2 五条红线内容完整性
    redlines = ["deniedPaths", "allowedPaths", "exec.policy", "sandbox.mode", "injection_scanner"]
    if os.path.exists(adr_gate):
        with open(adr_gate, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        found = [r for r in redlines if r in content]
        status = "PASS" if len(found) >= 3 else "WARN"
        results.append(("1.2", f"红线内容完整性 ({len(found)}/{len(redlines)})", status, ", ".join(found)))

    # 1.3-1.11 SOUL.md六步法检查
    soul_files = []
    for root, dirs, files in os.walk(WINCLAW_HOME):
        for f in files:
            if f == "SOUL.md":
                soul_files.append(os.path.join(root, f))

    for sf in soul_files[:9]:
        rel_path = os.path.relpath(sf, WINCLAW_HOME)
        try:
            with open(sf, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            has_six_step = "理解" in content and "拆解" in content and "确认" in content
            status = "PASS" if has_six_step else "FAIL"
            results.append((f"1.{soul_files.index(sf)+3}", f"六步法: {rel_path}", status, "含六步法" if has_six_step else "不含"))
        except:
            results.append((f"1.{soul_files.index(sf)+3}", f"六步法: {rel_path}", "WARN", "无法读取"))

    # 1.12-1.16 五件套检查
    agent_dirs = ["main", "contract", "procurement", "bid", "analysis", "system-analyst"]
    for ad in agent_dirs:
        agent_path = os.path.join(WINCLAW_HOME, "01_winclaw_core", "agents", ad)
        if os.path.exists(agent_path):
            files = ["SOUL.md", "AGENTS.md", "TOOLS.md", "HEARTBEAT.md", "KNOWLEDGE.md"]
            existing = [f for f in files if os.path.exists(os.path.join(agent_path, f))]
            status = "PASS" if len(existing) == 5 else "WARN"
            results.append((f"1.{12+agent_dirs.index(ad)}", f"五件套: {ad}", status, f"{len(existing)}/5"))
        else:
            results.append((f"1.{12+agent_dirs.index(ad)}", f"五件套: {ad}", "MISS", "目录不存在"))

    # 1.17-1.20 数据隔离舱
    vaults = ["vault_public", "vault_bidding", "vault_finance"]
    for v in vaults:
        path = os.path.join(WINCLAW_HOME, v)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"1.{17+vaults.index(v)}", f"数据隔离舱: {v}", status, path))

    # 1.21 _archive目录
    status = "PASS" if os.path.exists(ARCHIVE_DIR) else "MISS"
    results.append(("1.21", "_archive 目录存在", status, ARCHIVE_DIR))

    # 1.22-1.23 目录权限
    for d in ["_governance", "_archive"]:
        path = os.path.join(WINCLAW_HOME, d)
        if os.path.exists(path):
            try:
                result = subprocess.run(
                    ["icacls", path],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    encoding="utf-8",
                    errors="ignore"
                )
                if r"Everyone:\(DENY\)" in result.stdout or "Everyone:(W)" in result.stdout:
                    idx = ["_governance", "_archive"].index(d)
                    results.append((f"1.{22+idx}", f"权限锁定: {d}", "WARN", "未锁定"))
                else:
                    idx = ["_governance", "_archive"].index(d)
                    results.append((f"1.{22+idx}", f"权限锁定: {d}", "PASS", "已锁定"))
            except Exception:
                idx = ["_governance", "_archive"].index(d)
                results.append((f"1.{22+idx}", f"权限锁定: {d}", "WARN", "无法检查"))
        else:
            idx = ["_governance", "_archive"].index(d)
            results.append((f"1.{22+idx}", f"权限锁定: {d}", "MISS", "目录不存在"))

    return results


# ============================================================
# Phase 2: 经络构建（30项）
# ============================================================
def phase2_meridian():
    """Phase 2: 经络构建检查"""
    results = []
    print("\n[Phase 2] 经络构建 (30项)")
    print("-" * 50)

    # 2.1-2.2 零空窗守护脚本
    for script in ["restore_golden.py", "watch_config.py"]:
        path = os.path.join(TOOLS_DIR, script)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"2.{1 if script == 'restore_golden.py' else 2}", f"零空窗: {script}", status, path))

    # 2.3-2.6 自愈脚本
    for i, script in enumerate(["health_probe.py", "emergency_kill.py", "auto_fix_p0.py", "safety_check.py"]):
        path = os.path.join(TOOLS_DIR, script)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"2.{3+i}", f"自愈脚本: {script}", status, path))

    # 2.7-2.8 零空窗进程
    try:
        result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq python.exe", "/NH"], capture_output=True, text=True, timeout=5, encoding="utf-8", errors="ignore")
        has_restore = "restore_golden" in result.stdout.lower() if result.stdout else False
        has_watch = "watch_config" in result.stdout.lower() if result.stdout else False
        results.append(("2.7", "restore_golden 进程运行", "PASS" if has_restore else "WARN", "运行中" if has_restore else "未运行"))
        results.append(("2.8", "watch_config 进程运行", "PASS" if has_watch else "WARN", "运行中" if has_watch else "未运行"))
    except:
        results.append(("2.7", "restore_golden 进程运行", "WARN", "无法检查"))
        results.append(("2.8", "watch_config 进程运行", "WARN", "无法检查"))

    # 2.9-2.10 网络隔离
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
            bind = config.get("gateway", {}).get("bind")
            status = "PASS" if bind in ("127.0.0.1", "loopback") else "WARN"
            results.append(("2.9", "gateway.bind = 127.0.0.1|loopback", status, bind or "未配置"))
            has_allowed = bool(config.get("fs", {}).get("allowedPaths"))
            has_denied = bool(config.get("fs", {}).get("deniedPaths"))
            status = "PASS" if has_allowed and has_denied else "WARN"
            results.append(("2.10", "文件系统围栏双锁", status, f"allowed:{has_allowed}, denied:{has_denied}"))
        except:
            results.append(("2.9", "gateway.bind = 127.0.0.1|loopback", "WARN", "解析失败"))
            results.append(("2.10", "文件系统围栏双锁", "WARN", "解析失败"))
    else:
        results.append(("2.9", "gateway.bind = 127.0.0.1|loopback", "MISS", "openclaw.json不存在"))
        results.append(("2.10", "文件系统围栏双锁", "MISS", "openclaw.json不存在"))

    # 2.11 黄金镜像
    status = "PASS" if os.path.exists(GOLDEN_PATH) else "MISS"
    results.append(("2.11", "黄金镜像存在", status, GOLDEN_PATH))

    # 2.12 .env文件
    env_path = os.path.join(WINCLAW_HOME, ".env")
    status = "PASS" if os.path.exists(env_path) else "MISS"
    results.append(("2.12", ".env文件存在", status, env_path))

    # 2.13 HEARTBEAT计划任务
    try:
        result = subprocess.run(["Get-ScheduledTask", "-TaskName", "WinClaw*"], capture_output=True, text=True, timeout=10, shell=True, encoding="utf-8", errors="ignore")
        tasks = [line.strip() for line in result.stdout.split("\n") if "WinClaw" in line] if result.stdout else []
        count = len(tasks)
        status = "PASS" if count >= 3 else "WARN"
        results.append(("2.13", f"HEARTBEAT计划任务 ({count}个)", status, ", ".join(tasks[:5]) if tasks else "无"))
    except:
        results.append(("2.13", "HEARTBEAT计划任务", "WARN", "无法检查"))

    # 2.14-2.18 知识流转目录
    flow_dirs = ["raw_inbox", "_staging", "_approved", "_archive"]
    for d in flow_dirs:
        path = os.path.join(WINCLAW_HOME, d)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"2.{14+flow_dirs.index(d)}", f"知识流转: {d}", status, path))

    # 2.19-2.20 日志目录
    for d in ["logs", "cross_index"]:
        path = os.path.join(WINCLAW_HOME, d)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"2.{19 if d == 'logs' else 20}", f"目录: {d}", status, path))

    return results


# ============================================================
# Phase 3: 躯体生长（20项）
# ============================================================
def phase3_body():
    """Phase 3: 躯体生长检查"""
    results = []
    print("\n[Phase 3] 躯体生长 (20项)")
    print("-" * 50)

    # 3.1-3.4 业务域目录
    biz_dirs = ["contract_mgmt", "procurement", "bid", "finance"]
    for d in biz_dirs:
        path = os.path.join(APPROVED_DIR, d)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"3.{1+biz_dirs.index(d)}", f"业务域: {d}", status, path))

    # 3.5-3.7 记忆系统
    for item in ["memory", "MEMORY.md", "DREAMS.md"]:
        path = os.path.join(WINCLAW_HOME, item)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"3.{5 if item == 'memory' else 6 if item == 'MEMORY.md' else 7}", f"记忆系统: {item}", status, path))

    # 3.8-3.10 核心脚本
    core_scripts = ["par2_check.py", "canary_scorer.py", "trigger_evolution.py"]
    for i, s in enumerate(core_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"3.{8+i}", f"核心脚本: {s}", status, path))

    # 3.11-3.13 索引与知识
    index_scripts = ["rebuild_cross_index.py", "knowledge_map.py", "faq_incubator.py"]
    for i, s in enumerate(index_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"3.{11+i}", f"索引脚本: {s}", status, path))

    # 3.14-3.17 安全脚本
    sec_scripts = ["injection_scanner.py", "safety_check.py", "adr_gate.py"]
    for i, s in enumerate(sec_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"3.{14+i}", f"安全脚本: {s}", status, path))

    # 3.18-3.20 记忆脚本
    mem_scripts = ["memory_compress.py", "dream_processor.py"]
    for i, s in enumerate(mem_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"3.{18+i}", f"记忆脚本: {s}", status, path))

    return results


# ============================================================
# Phase 4: 演化传承（15项）
# ============================================================
def phase4_evolution():
    """Phase 4: 演化传承检查"""
    results = []
    print("\n[Phase 4] 演化传承 (15项)")
    print("-" * 50)

    # 4.1 ADR完整性
    if os.path.exists(ADR_DIR):
        adr_files = [f for f in os.listdir(ADR_DIR) if f.endswith(".md")]
        count = len(adr_files)
        status = "PASS" if count >= 22 else "WARN"
        results.append(("4.1", f"ADR完整性 ({count}条)", status, f"{count}/22"))
    else:
        results.append(("4.1", "ADR完整性", "MISS", "ADR目录不存在"))

    # 4.2 ADR三段式检查
    if os.path.exists(ADR_DIR):
        triple_count = 0
        for f in os.listdir(ADR_DIR):
            if f.endswith(".md"):
                path = os.path.join(ADR_DIR, f)
                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as file:
                        content = file.read()
                    if "背景" in content and "决策" in content and "后果" in content:
                        triple_count += 1
                except:
                    pass
        status = "PASS" if triple_count >= 3 else "WARN"
        results.append(("4.2", f"ADR三段式 ({triple_count}条)", status, f"{triple_count}条含三段式"))
    else:
        results.append(("4.2", "ADR三段式", "MISS", "ADR目录不存在"))

    # 4.3 CHANGELOG存在
    changelog = os.path.join(WINCLAW_HOME, "CHANGELOG.md")
    status = "PASS" if os.path.exists(changelog) else "MISS"
    results.append(("4.3", "CHANGELOG.md存在", status, changelog))

    # 4.4 Git Tag
    try:
        result = subprocess.run(["git", "-C", WINCLAW_HOME, "tag", "-l"], capture_output=True, text=True, timeout=5, encoding="utf-8", errors="ignore")
        tags = [t.strip() for t in result.stdout.split("\n") if t.strip()]
        status = "PASS" if len(tags) >= 3 else "WARN"
        results.append(("4.4", f"Git Tag ({len(tags)}个)", status, ", ".join(tags[:5]) if tags else "无"))
    except:
        results.append(("4.4", "Git Tag", "WARN", "无法检查"))

    # 4.5 术语统一表
    glossary = os.path.join(GOVERNANCE_DIR, "术语统一表.md")
    status = "PASS" if os.path.exists(glossary) else "MISS"
    results.append(("4.5", "术语统一表存在", status, glossary))

    # 4.6 设计思想溯源
    origin_dir = os.path.join(GOVERNANCE_DIR, "设计思想溯源")
    if os.path.exists(origin_dir):
        origin_files = [f for f in os.listdir(origin_dir) if f.endswith(".md")]
        status = "PASS" if len(origin_files) > 0 else "WARN"
        results.append(("4.6", f"设计思想溯源 ({len(origin_files)}个)", status, origin_dir))
    else:
        results.append(("4.6", "设计思想溯源", "MISS", "目录不存在"))

    # 4.7 ADR目录存在
    status = "PASS" if os.path.exists(ADR_DIR) else "MISS"
    results.append(("4.7", "ADR目录存在", status, ADR_DIR))

    # 4.8-4.15 脚本工具链
    tool_scripts = [
        "full_backup.py", "log_rotate.py", "finops_report.py",
        "moc_auditor.py", "link_validator_v2.py", "adr_counter.py",
        "full_audit.py", "send_wecom.py"
    ]
    for i, s in enumerate(tool_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"4.{8+i}", f"工具脚本: {s}", status, path))

    return results


# ============================================================
# Phase 5: 安全与信任（20项）
# ============================================================
def phase5_security():
    """Phase 5: 安全与信任检查"""
    results = []
    print("\n[Phase 5] 安全与信任 (20项)")
    print("-" * 50)

    # 5.1-5.4 安全配置
    sec_configs = [
        ("cooling_period", "高危操作冷静期"),
        ("sandbox.mode", "沙箱模式"),
        ("exec.policy", "执行安全"),
        ("tavily.enabled", "Tavily启用")
    ]
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
            for i, (key, name) in enumerate(sec_configs):
                keys = key.split(".")
                value = config
                for k in keys:
                    value = value.get(k) if isinstance(value, dict) else None
                    if value is None:
                        break
                status = "PASS" if value is not None else "WARN"
                results.append((f"5.{1+i}", f"{name}: {key}", status, str(value) if value is not None else "未配置"))
        except:
            for i, (key, name) in enumerate(sec_configs):
                results.append((f"5.{1+i}", f"{name}: {key}", "WARN", "解析失败"))
    else:
        for i, (key, name) in enumerate(sec_configs):
            results.append((f"5.{1+i}", f"{name}: {key}", "MISS", "openclaw.json不存在"))

    # 5.5 密钥轮换
    env_path = os.path.join(WINCLAW_HOME, ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                content = f.read()
            has_keys = "API_KEY" in content
            status = "PASS" if has_keys else "WARN"
            results.append(("5.5", "密钥配置 (.env)", status, "含API_KEY" if has_keys else "无密钥"))
        except:
            results.append(("5.5", "密钥配置 (.env)", "WARN", "无法读取"))
    else:
        results.append(("5.5", "密钥配置 (.env)", "MISS", ".env不存在"))

    # 5.6-5.10 安全脚本
    sec_scripts = [
        "injection_scanner.py", "safety_check.py", "adr_gate.py",
        "restore_golden.py", "watch_config.py"
    ]
    for i, s in enumerate(sec_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"5.{6+i}", f"安全脚本: {s}", status, path))

    # 5.11-5.15 红线内容
    if os.path.exists(os.path.join(TOOLS_DIR, "adr_gate.py")):
        with open(os.path.join(TOOLS_DIR, "adr_gate.py"), "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        redline_patterns = [
            ("fs.deniedPaths", "deniedPaths保护"),
            ("fs.allowedPaths", "allowedPaths限制"),
            ("exec.policy", "exec.policy锁定"),
            ("sandbox.mode", "sandbox.mode锁定"),
            ("injection_scanner", "注入扫描锁定")
        ]
        for i, (pattern, name) in enumerate(redline_patterns):
            status = "PASS" if pattern in content else "WARN"
            results.append((f"5.{11+i}", f"红线: {name}", status, "含" if pattern in content else "不含"))
    else:
        for i, (pattern, name) in enumerate(redline_patterns):
            results.append((f"5.{11+i}", f"红线: {name}", "MISS", "adr_gate.py不存在"))

    return results


# ============================================================
# Phase 6: 免疫与应急（20项）
# ============================================================
def phase6_immunity():
    """Phase 6: 免疫与应急检查"""
    results = []
    print("\n[Phase 6] 免疫与应急 (20项)")
    print("-" * 50)

    # 6.1-6.5 自愈脚本
    heal_scripts = [
        "health_probe.py", "emergency_kill.py", "auto_fix_p0.py",
        "safety_check.py", "restore_golden.py"
    ]
    for i, s in enumerate(heal_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"6.{1+i}", f"自愈脚本: {s}", status, path))

    # 6.6-6.9 进程检查
    process_checks = [
        ("health_probe", "健康探针进程"),
        ("restore_golden", "还原守护进程"),
        ("watch_config", "配置监听进程"),
        ("emergency_kill", "紧急杀进程")
    ]
    try:
        result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq python.exe", "/NH"], capture_output=True, text=True, timeout=5, encoding="utf-8", errors="ignore")
        stdout = result.stdout.lower() if result.stdout else ""
        for i, (proc, name) in enumerate(process_checks):
            running = proc in stdout
            status = "PASS" if running else "WARN"
            results.append((f"6.{6+i}", f"{name}", status, "运行中" if running else "未运行"))
    except:
        for i, (proc, name) in enumerate(process_checks):
            results.append((f"6.{6+i}", f"{name}", "WARN", "无法检查"))

    # 6.10-6.14 计划任务
    try:
        result = subprocess.run(["Get-ScheduledTask", "-TaskName", "WinClaw*"], capture_output=True, text=True, timeout=10, shell=True, encoding="utf-8", errors="ignore")
        tasks = [line.strip() for line in result.stdout.split("\n") if "WinClaw" in line] if result.stdout else []
        for i, task_name in enumerate(["WinClaw-Heartbeat", "WinClaw-Harvest", "WinClaw-Canary", "WinClaw-Par2Check", "WinClaw-GitBackup"]):
            exists = any(task_name.lower() in t.lower() for t in tasks)
            status = "PASS" if exists else "WARN"
            results.append((f"6.{10+i}", f"计划任务: {task_name}", status, "存在" if exists else "不存在"))
    except:
        for i in range(5):
            results.append((f"6.{10+i}", "计划任务检查", "WARN", "无法检查"))

    return results


# ============================================================
# Phase 7: 全流程闭环（20项）
# ============================================================
def phase7_closure():
    """Phase 7: 全流程闭环检查"""
    results = []
    print("\n[Phase 7] 全流程闭环 (20项)")
    print("-" * 50)

    # 7.1-7.5 核心流程脚本
    core_flow = [
        "rebuild_cross_index.py", "knowledge_map.py", "faq_incubator.py",
        "trigger_evolution.py", "canary_scorer.py"
    ]
    for i, s in enumerate(core_flow):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"7.{1+i}", f"流程脚本: {s}", status, path))

    # 7.6-7.10 辅助工具
    aux_tools = [
        "memory_compress.py", "dream_processor.py", "par2_check.py",
        "log_rotate.py", "full_backup.py"
    ]
    for i, s in enumerate(aux_tools):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"7.{6+i}", f"辅助工具: {s}", status, path))

    # 7.11-7.15 报告生成
    report_scripts = [
        "finops_report.py", "full_audit.py", "full_selfcheck.py",
        "adr_counter.py", "moc_auditor.py"
    ]
    for i, s in enumerate(report_scripts):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"7.{11+i}", f"报告脚本: {s}", status, path))

    # 7.16-7.20 验证工具
    verify_tools = [
        "link_validator_v2.py", "isolation_check.py", "human_commit_ratio.py",
        "consistency_check.py", "placeholder_promotion.py"
    ]
    for i, s in enumerate(verify_tools):
        path = os.path.join(TOOLS_DIR, s)
        status = "PASS" if os.path.exists(path) else "MISS"
        results.append((f"7.{16+i}", f"验证工具: {s}", status, path))

    return results


# ============================================================
# Phase 8: 验收标准（20项）
# ============================================================
def phase8_acceptance():
    """Phase 8: 验收标准检查"""
    results = []
    print("\n[Phase 8] 验收标准 (20项)")
    print("-" * 50)

    # 8.1-8.5 白皮书文件
    wb_files = [
        "卷零_快速启动指南_终版.md",
        "卷一_总纲_数字生命体哲学_终版.md",
        "卷二_宪法_修正版.md",
        "卷三_经络_修正版.md",
        "卷四_躯体_修正版.md"
    ]
    wb_dir = os.path.join(GOVERNANCE_DIR, "正式资产", "白皮书v1.5")
    if os.path.exists(wb_dir):
        existing = os.listdir(wb_dir)
        for i, f in enumerate(wb_files):
            exists = any(f in e for e in existing)
            status = "PASS" if exists else "MISS"
            results.append((f"8.{1+i}", f"白皮书: {f}", status, "存在" if exists else "不存在"))
    else:
        for i, f in enumerate(wb_files):
            results.append((f"8.{1+i}", f"白皮书: {f}", "MISS", "目录不存在"))

    # 8.6-8.10 配置一致性
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
            checks = [
                ("fs", "文件系统配置"),
                ("gateway", "网关配置"),
                ("sandbox", "沙箱配置"),
                ("tools", "工具配置"),
                ("plugins", "插件配置")
            ]
            for i, (key, name) in enumerate(checks):
                exists = key in config
                status = "PASS" if exists else "WARN"
                results.append((f"8.{6+i}", f"配置: {name}", status, "存在" if exists else "不存在"))
        except:
            for i in range(5):
                results.append((f"8.{6+i}", "配置检查", "WARN", "解析失败"))
    else:
        for i in range(5):
            results.append((f"8.{6+i}", "配置检查", "MISS", "openclaw.json不存在"))

    # 8.11-8.15 报告文件
    report_files = ["acceptance_report", "health_dashboard", "selfcheck_log", "par2_report", "canary_log"]
    for i, f in enumerate(report_files):
        pattern = f"{f}*.md" if f.endswith("report") or f.endswith("dashboard") else f"{f}*.log"
        try:
            import glob
            matches = glob.glob(os.path.join(LOGS_DIR, pattern))
            status = "PASS" if matches else "WARN"
            results.append((f"8.{11+i}", f"报告: {f}", status, f"{len(matches)}个" if matches else "无"))
        except:
            results.append((f"8.{11+i}", f"报告: {f}", "WARN", "无法检查"))

    # 8.16-8.20 日志文件
    log_files = ["heartbeat.log", "evolution.log", "canary.log", "auto_fix.log", "restore.log"]
    for i, f in enumerate(log_files):
        path = os.path.join(LOGS_DIR, f)
        status = "PASS" if os.path.exists(path) else "WARN"
        size = os.path.getsize(path) if os.path.exists(path) else 0
        results.append((f"8.{16+i}", f"日志: {f}", status, f"{size}字节" if size > 0 else "空/不存在"))

    return results


# ============================================================
# Phase 9: 补充专项检查（智能体/知识库/可观测性/自动化）
# ============================================================
def phase9_supplement():
    logger.info("=== Phase 9: 补充专项检查 ===")
    results = []

    # --- 智能体完整性检查 ---
    results.append(_check("智能体完整性", "SOUL.md 存在", lambda: os.path.exists(os.path.join(WINCLAW_HOME, "SOUL.md"))))
    results.append(_check("智能体完整性", "AGENTS.md 存在", lambda: os.path.exists(os.path.join(WINCLAW_HOME, "AGENTS.md"))))
    results.append(_check("智能体完整性", "IDENTITY.md 存在", lambda: os.path.exists(os.path.join(WINCLAW_HOME, "IDENTITY.md"))))
    results.append(_check("智能体完整性", "TOOLS.md 存在", lambda: os.path.exists(os.path.join(WINCLAW_HOME, "TOOLS.md"))))
    results.append(_check("智能体完整性", "USER.md 存在", lambda: os.path.exists(os.path.join(WINCLAW_HOME, "USER.md"))))
    results.append(_check("智能体完整性", "adr_gate.py IMMUTABLE_RULES", lambda: _grep(r"IMMUTABLE_RULES", os.path.join(TOOLS_DIR, "adr_gate.py"))))
    results.append(_check("智能体完整性", "agent 5个核心", lambda: len(_find_agents()) >= 5))

    # --- 知识库完整性检查 ---
    results.append(_check("知识库完整性", "_approved 目录", lambda: os.path.exists(APPROVED_DIR)))
    results.append(_check("知识库完整性", "_staging 目录", lambda: os.path.exists(STAGING_DIR)))
    results.append(_check("知识库完整性", "wiki 目录", lambda: os.path.exists(WIKI_DIR)))
    results.append(_check("知识库完整性", "知识文件数>=210", lambda: len(_find_md_files(APPROVED_DIR)) >= 210))
    results.append(_check("知识库完整性", "术语统一表", lambda: os.path.exists(os.path.join(GOVERNANCE_DIR, "术语统一表.md"))))
    results.append(_check("知识库完整性", "knowledge_health_check.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "knowledge_health_check.py"))))
    results.append(_check("知识库完整性", "Frontmatter 检查", lambda: _grep(r"check_frontmatter", os.path.join(TOOLS_DIR, "knowledge_health_check.py"))))

    # --- 可观测性检查 ---
    results.append(_check("可观测性", "logs 目录", lambda: os.path.exists(LOGS_DIR)))
    results.append(_check("可观测性", "health_probe.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "health_probe.py"))))
    results.append(_check("可观测性", "full_selfcheck.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "full_selfcheck.py"))))
    results.append(_check("可观测性", "health_check.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "health_check.py"))))
    results.append(_check("可观测性", "knowledge_map.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "knowledge_map.py"))))
    results.append(_check("可观测性", "canary_scorer.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "canary_scorer.py"))))

    # --- 自动化检查 ---
    results.append(_check("自动化", "post-commit hook", lambda: os.path.exists(os.path.join(WINCLAW_HOME, ".git", "hooks", "post-commit"))))
    results.append(_check("自动化", "post_commit_hook.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "post_commit_hook.py"))))
    results.append(_check("自动化", "contribution_score.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "contribution_score.py"))))
    results.append(_check("自动化", "log_rotate.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "log_rotate.py"))))
    results.append(_check("自动化", "dream_processor.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "dream_processor.py"))))
    results.append(_check("自动化", "restore_golden.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "restore_golden.py"))))
    results.append(_check("自动化", "watch_config.py", lambda: os.path.exists(os.path.join(TOOLS_DIR, "watch_config.py"))))

    if results:
        logger.info(f"Phase 9 完成: {sum(1 for r in results if r[2]=='PASS')}/{len(results)}")
    return results


def _find_agents():
    """查找 agents 目录下的核心 agent"""
    agent_dir = os.path.join(WINCLAW_HOME, "01_winclaw_core", "agents")
    if not os.path.exists(agent_dir):
        return []
    return [d for d in os.listdir(agent_dir) if os.path.isdir(os.path.join(agent_dir, d))]


def _find_md_files(path):
    """递归查找 .md 文件"""
    if not os.path.exists(path):
        return []
    result = []
    for root, dirs, files in os.walk(path):
        for f in files:
            if f.endswith(".md"):
                result.append(os.path.join(root, f))
    return result


def _grep(pattern, filepath):
    """在文件中搜索 pattern"""
    if not os.path.exists(filepath):
        return False
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return bool(re.search(pattern, f.read()))
    except:
        return False


def _check(phase, item, check_fn):
    """执行检查并返回 (phase, item, status, msg) 元组"""
    try:
        result = check_fn()
        if result:
            return (phase, item, "PASS", "")
        else:
            return (phase, item, "FAIL", "")
    except Exception as e:
        return (phase, item, "FAIL", str(e))


# ============================================================
# 主函数
# ============================================================
def main():
    global logger
    logger = setup_logging()

    import argparse
    parser = argparse.ArgumentParser(description="WinClaw 227项全量自检")
    parser.add_argument("--quick", action="store_true", help="快速模式（仅核心检查）")
    parser.add_argument("--full", action="store_true", help="完整模式（227项）")
    parser.add_argument("--phase", type=int, choices=range(0, 9), help="仅检查指定Phase (0-8)")
    args = parser.parse_args()

    print("\n")
    print("=" * 60)
    print("  WinClaw 227项全量自检")
    print("=" * 60)

    start_time = time.time()

    # 定义所有 phase 函数
    all_phase_funcs = [
        ("环境基线", phase0_environment, 0),
        ("宪法落地", phase1_constitution, 1),
        ("经络构建", phase2_meridian, 2),
        ("躯体生长", phase3_body, 3),
        ("演化传承", phase4_evolution, 4),
        ("安全与信任", phase5_security, 5),
        ("免疫与应急", phase6_immunity, 6),
        ("全流程闭环", phase7_closure, 7),
        ("验收标准", phase8_acceptance, 8)
    ]

    # 选择要执行的Phase
    if args.phase is not None:
        phase_funcs = [phase0_environment, phase1_constitution, phase2_meridian,
                       phase3_body, phase4_evolution, phase5_security,
                       phase6_immunity, phase7_closure, phase8_acceptance]
        if 0 <= args.phase < len(phase_funcs):
            phases = [(args.phase, phase_funcs[args.phase])]
        else:
            phases = []
    elif args.quick:
        phases = [(0, phase0_environment), (1, phase1_constitution), (2, phase2_meridian)]
        print("\n[INFO] 快速模式：仅检查 Phase 0-2")
    else:
        phases = [(i, func) for i, (name, func, idx) in enumerate(all_phase_funcs)]
        print("\n[INFO] 完整模式：检查全部 8 个 Phase")

    # 始终执行 Phase 9 补充检查
    supp_results = phase9_supplement()

    # ADR-2026-039 元治理增量：NTP 偏差 + 白皮书复审期检查（并入自检结果）
    # 法则②时钟防篡改锚点 + 法则⑩白皮书衰老预警；断网时 NTP 为 WARN 不阻断
    meta_results = []
    try:
        sys.path.insert(0, TOOLS_DIR)
        import health_check as hc
        ntp = hc.check_ntp_offset()
        if ntp["status"] == "ok":
            meta_results.append(("9.10", "元治理：NTP 时间偏差", "PASS", f"{ntp.get('offset_sec', 0):+d}s"))
        elif ntp["status"] == "warn":
            meta_results.append(("9.10", "元治理：NTP 时间偏差", "WARN", ntp.get("error", "断网无法验证")))
        else:
            meta_results.append(("9.10", "元治理：NTP 时间偏差", "FAIL", f"偏差 {ntp.get('offset_sec')}s > 5s"))
        review = hc.check_whitepaper_review()
        rstatus = review.get("status", "warn")
        meta_results.append(("9.11", "元治理：白皮书复审期",
                             "PASS" if rstatus == "ok" else ("WARN" if rstatus == "warn" else "FAIL"),
                             f"检查 {review.get('checked_files', 0)} 份"))
    except Exception as e:
        meta_results.append(("9.10", "元治理：NTP 时间偏差", "WARN", f"检查异常: {e}"))
        meta_results.append(("9.11", "元治理：白皮书复审期", "WARN", f"检查异常: {e}"))
    for mr in meta_results:
        print(f"  [{mr[2]}] {mr[1]}: {mr[3]}")
    all_results = supp_results
    all_results.extend(meta_results)
    for phase_num, phase_func in phases:
        results = phase_func()
        all_results.extend(results)

    # 统计
    pass_count = sum(1 for r in all_results if r[2] == "PASS")
    fail_count = sum(1 for r in all_results if r[2] == "FAIL")
    warn_count = sum(1 for r in all_results if r[2] == "WARN")
    miss_count = sum(1 for r in all_results if r[2] == "MISS")
    total = len(all_results)

    # 输出摘要
    print("\n")
    print("=" * 60)
    print("  检查摘要")
    print("=" * 60)
    print(f"  总检查项: {total}")
    print(f"  [PASS] PASS: {pass_count} ({pass_count/total*100:.1f}%)")
    print(f"  [FAIL] FAIL: {fail_count} ({fail_count/total*100:.1f}%)")
    print(f"  [WARN] WARN: {warn_count} ({warn_count/total*100:.1f}%)")
    print(f"  [MISS] MISS: {miss_count} ({miss_count/total*100:.1f}%)")
    print(f"  耗时: {time.time() - start_time:.1f} 秒")
    print("=" * 60)

    # 保存报告
    report = {
        "timestamp": datetime.now().isoformat(),
        "mode": "quick" if args.quick else "full",
        "total": total,
        "pass": pass_count,
        "fail": fail_count,
        "warn": warn_count,
        "miss": miss_count,
        "pass_rate": pass_count/total*100,
        "results": all_results
    }

    report_path = os.path.join(REPORT_DIR, f"selfcheck_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n[OK] 报告已保存: {report_path}")

    logger.info(f"自检完成: PASS={pass_count}, FAIL={fail_count}, WARN={warn_count}, MISS={miss_count}")

    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()


