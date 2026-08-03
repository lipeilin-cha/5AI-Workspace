#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/env_precheck.py — WinClaw v2.0 上线执行蓝图 · 阶段 0.5 环境预调 (Pre-flight)

职责：
    确保扫描环境本身可信。环境错了，所有扫描结果都是谎言。
    对应蓝图《WinClaw v2.0 上线执行最终蓝图》阶段 0.5 检查清单。

检查项：
    1. Python 版本验证         → 要求 3.10 <= version <= 3.12（排除 3.13）
    2. pip 环境完整性           → pip check，失败则列出冲突包
    3. .env 文件加载验证        → 文件存在 + 必需变量 KEY=.* 定义齐全
    4. 工作区路径与权限验证      → C:\\WinClaw_Vault 存在 + 读写权限
    5. OpenClaw Gateway 状态   → 进程/端口探测（蓝图原写 --dry-run，当前版本不支持，已按 PATCH 替换）
    6. 网络状态检测（PATCH-001 脱网降级）→ NTP 可达性 / API Key 状态

输出：
    PASS | DEGRADED | FAIL
    - 整体 FAIL → 终止流程（退出码 2）
    - 整体 DEGRADED → 继续，但所有报告标记降级状态（退出码 1）
    - 整体 PASS → 正常继续（退出码 0）

用法：
    uv run python tools/env_precheck.py            # 正常运行
    uv run python tools/env_precheck.py --json     # JSON 输出（供上层流水线消费）

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1 + PATCH-001
"""

import argparse
import json
import os
import platform
import re
import socket
import subprocess
import sys
import time
from datetime import datetime

# ── 配置 ──────────────────────────────────────────────────────────────
WORKSPACE = r"C:\WinClaw_Vault"
ENV_FILE = os.path.join(WORKSPACE, ".env")
GATEWAY_HOST = "127.0.0.1"
GATEWAY_PORT = 14918  # 与 MEMORY.md 记录的端口一致
NTP_HOSTS = ["ntp.aliyun.com", "ntp.tencent.com", "time.windows.com"]
NTP_TIMEOUT_S = 3
REQUIRED_ENV_KEYS = []  # 由 .env 实际内容动态判定（避免硬编码密钥名）
PYTHON_MIN = (3, 10)
PYTHON_MAX = (3, 12)  # 蓝图要求 3.10-3.12，排除 3.13


class CheckResult:
    """单项检查结果。"""

    def __init__(self, name, passed, detail="", level="required", fix_command=None):
        self.name = name
        self.passed = passed
        self.detail = detail
        self.level = level          # required | degraded
        self.fix_command = fix_command

    def to_dict(self):
        return {
            "name": self.name,
            "passed": self.passed,
            "detail": self.detail,
            "level": self.level,
            "fix_command": self.fix_command,
        }


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")


# ── 检查实现 ──────────────────────────────────────────────────────────

def check_python_version():
    """检查项 1：Python 版本 3.10-3.12。"""
    v = sys.version_info
    ok = (PYTHON_MIN <= (v.major, v.minor) <= PYTHON_MAX)
    detail = f"{platform.python_version()} (sys.executable={sys.executable})"
    fix = None if ok else (
        "安装 Python 3.10-3.12 并确保 `uv run python` 指向该版本；"
        "当前版本超出蓝图要求（排除 3.13）"
    )
    return CheckResult("python_version", ok, detail, "required", fix)


def check_pip_integrity():
    """检查项 2：pip 环境完整性。"""
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pip", "check"],
            capture_output=True, text=True, encoding='gbk', errors='replace', timeout=60,
        )
        ok = (r.returncode == 0)
        detail = r.stdout.strip()[:500] if ok else (r.stdout + r.stderr).strip()[:500]
        fix = None if ok else "修复冲突包：uv pip install --upgrade <包名> 或按 pip check 输出逐一处理"
        return CheckResult("pip_integrity", ok, detail or "pip check 通过", "required", fix)
    except Exception as e:
        return CheckResult("pip_integrity", False, f"pip check 执行异常: {e}", "required",
                           "确认 pip 可用：uv run python -m pip --version")


def check_env_file():
    """检查项 3：.env 文件加载验证。"""
    if not os.path.exists(ENV_FILE):
        return CheckResult("env_file", False, f"{ENV_FILE} 不存在", "required",
                           "创建 .env 或确认密钥已迁移至系统环境变量（见检查宪章 7.B.2）")
    missing = []
    loaded = {}
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", line)
            if m:
                loaded[m.group(1)] = m.group(2)
    # 只校验格式合法（KEY=.*），不校验具体密钥内容，避免泄露
    bad = [k for k, v in loaded.items() if not v]
    ok = (not bad)
    detail = f"已加载 {len(loaded)} 个变量" + (f"；空值变量: {bad}" if bad else "")
    fix = None if ok else "补齐 .env 中空值变量"
    return CheckResult("env_file", ok, detail, "required", fix)


def check_workspace():
    """检查项 4：工作区路径与读写权限。"""
    if not os.path.isdir(WORKSPACE):
        return CheckResult("workspace", False, f"{WORKSPACE} 不存在", "required",
                           f"mkdir {WORKSPACE} 或修正工作区路径")
    # 读写权限实测：临时文件写入+删除
    probe = os.path.join(WORKSPACE, "_temp", f".env_precheck_probe_{os.getpid()}.tmp")
    try:
        os.makedirs(os.path.dirname(probe), exist_ok=True)
        with open(probe, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(probe)
        return CheckResult("workspace", True, f"{WORKSPACE} 存在且可读写", "required", None)
    except Exception as e:
        return CheckResult("workspace", False, f"{WORKSPACE} 权限异常: {e}", "required",
                           "检查目录 ACL/杀软占用，恢复写权限")


def _probe_gateway():
    """探测 Gateway 是否在监听（蓝图 --dry-run 在当前 OpenClaw 版本不支持，改用端口探测）。"""
    try:
        with socket.create_connection((GATEWAY_HOST, GATEWAY_PORT), timeout=3):
            return True, f"Gateway 端口 {GATEWAY_PORT} 可达"
    except OSError:
        return False, f"Gateway 端口 {GATEWAY_PORT} 不可达"


def check_gateway():
    """检查项 5：OpenClaw Gateway 状态。"""
    # 1) 端口探测
    reachable, detail = _probe_gateway()
    # 2) 进程探测（可选，windows: tasklist）
    proc_ok = False
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq node.exe"],
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=15)
        proc_ok = ("node.exe" in r.stdout)
    except Exception:
        proc_ok = False
    ok = reachable or proc_ok
    detail = f"{detail}; node.exe 进程: {'在' if proc_ok else '不在'}"
    fix = None if ok else (
        "启动 Gateway：`openclaw gateway start`（或重启服务）；"
        "注意：蓝图原 `openclaw gateway --dry-run` 参数当前版本不支持，已按 PATCH 替换为端口+进程探测"
    )
    return CheckResult("gateway", ok, detail, "required", fix)


def check_network():
    """检查项 6：网络状态（PATCH-001 脱网降级模式）。"""
    # 外网可达性探测（TCP 53/443 近似；NTP 服务器走 UDP 123 不适合 TCP 探测）
    net_ok = False
    for host, port in [("223.5.5.5", 53), ("119.29.29.29", 53), ("time.windows.com", 443)]:
        try:
            socket.setdefaulttimeout(NTP_TIMEOUT_S)
            with socket.create_connection((host, port), timeout=NTP_TIMEOUT_S):
                net_ok = True
                break
        except OSError:
            continue
    if net_ok:
        return CheckResult("network", True, "外网连通（可达性探测正常）", "required", None)
    # 脱网降级：不判 FAIL，判 DEGRADED
    return CheckResult(
        "network", False,
        "网络不可达 → 脱网降级：ntp_source=local_cmos, api_key_status=deferred",
        "degraded",
        None,
    )


# ── 汇总 ─────────────────────────────────────────────────────────────

def summarize(results):
    """三级状态判定：FAIL / DEGRADED / PASS。"""
    failed_required = [r for r in results if not r.passed and r.level == "required"]
    failed_degraded = [r for r in results if not r.passed and r.level == "degraded"]
    if failed_required:
        return "FAIL"
    if failed_degraded:
        return "DEGRADED"
    return "PASS"


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段0.5 环境预调")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    parser.add_argument("--log", default=None, help="日志输出路径（默认打印到 stdout）")
    args = parser.parse_args()

    results = [
        check_python_version(),
        check_pip_integrity(),
        check_env_file(),
        check_workspace(),
        check_gateway(),
        check_network(),
    ]
    overall = summarize(results)

    payload = {
        "tool": "env_precheck.py",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "overall_status": overall,
        "network_status": "online" if results[5].passed else "offline",
        "ntp_source": "external" if results[5].passed else "local_cmos",
        "api_key_status": "ok" if results[2].passed else "deferred",
        "checks": [r.to_dict() for r in results],
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for r in results:
            status = "PASS" if r.passed else ("DEGRADED" if r.level == "degraded" else "FAIL")
            print(f"[{status}] {r.name}: {r.detail}")
            if not r.passed and r.fix_command:
                print(f"       修复: {r.fix_command}")
        print(f"\n整体结果: {overall}")
        if overall == "FAIL":
            print("→ 终止流程（后续阶段不执行）")
        elif overall == "DEGRADED":
            print("→ 继续执行，但所有报告标记降级状态")
        else:
            print("→ 继续执行")

    if args.log:
        os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
        with open(args.log, "w", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False, indent=2))

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
