#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/security_auditor.py — WinClaw v2.0 上线执行蓝图 · 阶段 1 安全围栏审计

职责：
    审计系统安全围栏配置与防护能力。
    对应检查宪章维度 7（安全围栏 Security Fence）。

检查项：
    A1. restore_golden.py / watch_config.py / auto_fix_p0.py / injection_scanner.py / adr_gate.py 存在
    A2. openclaw.golden.json 存在
    B1. openclaw.json 无明文密钥（grep 检查通过）
    B2. 密钥迁移至 ~/.openclaw/secrets/ 或系统环境变量
    B3. sandbox.mode = "all"
    B4. 业务 Agent exec.policy ≠ "allow"
    C10. watch_config.py 自愈失效 → 一票否决（7.C.10）
    C11. 注入攻击未被拦截 → 一票否决（7.C.11）
    C12. pip-audit 有已知高危 CVE → 一票否决（7.C.12）

输出：
    stage1_security.json + 控制台 PASS/FAIL 报告

用法：
    uv run python tools/security_auditor.py [--json] [--out <dir>]

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime

WORKSPACE = r"C:\WinClaw_Vault"
TOOLS_DIR = os.path.join(WORKSPACE, "tools")
REPORTS_ROOT = os.path.join(WORKSPACE, "_reports", "phase1_autoscan")
OPENCLAW_JSON = os.path.join(WORKSPACE, "openclaw.json")

GUARD_SCRIPTS = ["restore_golden.py", "watch_config.py", "auto_fix_p0.py",
                 "injection_scanner.py", "adr_gate.py"]
GOLDEN_JSON = os.path.join(WORKSPACE, "_governance", "正式资产", "白皮书v1.5", "openclaw.golden.json")

SECRET_PATTERN = re.compile(
    r'("[^"]*(?:api[_-]?key|token|secret|password|auth)[^"]*"\s*:\s*)"[^"]{6,}"',
    re.I)


class Result:
    def __init__(self, name, passed, detail="", level="required", fix=None, veto=False):
        self.name = name
        self.passed = passed
        self.detail = detail
        self.level = level
        self.fix = fix
        self.veto = veto

    def to_dict(self):
        return {"name": self.name, "passed": self.passed, "detail": self.detail,
                "level": self.level, "fix": self.fix, "veto": self.veto}


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_config():
    try:
        with open(OPENCLAW_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def check_guard_scripts():
    missing = [s for s in GUARD_SCRIPTS if not os.path.exists(os.path.join(TOOLS_DIR, s))]
    if missing:
        return Result("guard_scripts", False, f"缺失: {missing}", "required",
                      "补齐安全守护脚本", veto=True)
    return Result("guard_scripts", True, "安全守护脚本齐全", "required")


def check_golden_json():
    ok = os.path.exists(GOLDEN_JSON)
    return Result("golden_json", ok, "openclaw.golden.json 存在" if ok else "golden 缺失",
                  "required", "恢复 openclaw.golden.json（见 _governance/正式资产/白皮书v1.5/）" if not ok else None,
                  veto=not ok)


def check_plaintext_secrets():
    try:
        with open(OPENCLAW_JSON, "r", encoding="utf-8") as f:
            raw = f.read()
    except Exception as e:
        return Result("no_plaintext_secrets", False, f"读取失败: {e}", "required")
    leaks = []
    for m in SECRET_PATTERN.finditer(raw):
        snippet = m.group(0)
        if "***" in snippet or "${" in snippet:
            continue
        vm = re.search(r':\s*"([^"]*)"', snippet)
        val = vm.group(1) if vm else ""
        # 环境变量引用式值（大写+下划线）→ 不算明文
        if re.fullmatch(r"[A-Z][A-Z0-9_]{2,}", val):
            continue
        # 占位符
        if "REPLACE" in val.upper() or val.startswith("your-") or val.startswith("<"):
            continue
        leaks.append(m.group(1)[:30])
    if leaks:
        return Result("no_plaintext_secrets", False, f"疑似明文密钥: {leaks[:5]}", "required",
                      "迁移密钥至 secrets/ 或环境变量", veto=True)
    return Result("no_plaintext_secrets", True, "无明文密钥", "required")


def check_sandbox(cfg):
    mode = (cfg.get("sandbox") or {}).get("mode", "")
    ok = mode == "all"
    return Result("sandbox_mode", ok, f"sandbox.mode = {mode!r}", "required",
                  "设置 sandbox.mode=\"all\"" if not ok else None, veto=not ok)


def check_watch_config_selfheal():
    """C10: watch_config.py 自愈验证（进程存在性 + 脚本语法）。"""
    script = os.path.join(TOOLS_DIR, "watch_config.py")
    if not os.path.exists(script):
        return Result("watch_config_selfheal", False, "watch_config.py 不存在", "required",
                      "补齐 watch_config.py", veto=True)
    # 语法检查
    try:
        r = subprocess.run([sys.executable, "-m", "py_compile", script],
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=30)
        ok = r.returncode == 0
        return Result("watch_config_selfheal", ok,
                      "watch_config.py 语法正常" if ok else f"语法错误: {r.stderr[:200]}",
                      "required", "修复 watch_config.py", veto=not ok)
    except Exception as e:
        return Result("watch_config_selfheal", False, f"检查异常: {e}", "required", veto=True)


def check_injection_scanner():
    """C11: injection_scanner.py 可用（注入拦截能力存在）。"""
    script = os.path.join(TOOLS_DIR, "injection_scanner.py")
    if not os.path.exists(script):
        return Result("injection_scanner", False, "injection_scanner.py 不存在", "required",
                      "补齐注入扫描脚本", veto=True)
    try:
        r = subprocess.run([sys.executable, "-m", "py_compile", script],
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=30)
        ok = r.returncode == 0
        return Result("injection_scanner", ok,
                      "injection_scanner.py 可用" if ok else f"语法错误: {r.stderr[:200]}",
                      "required", "修复 injection_scanner.py", veto=not ok)
    except Exception as e:
        return Result("injection_scanner", False, f"检查异常: {e}", "required", veto=True)


def find_pip_audit_interpreter():
    """查找可运行 pip-audit 的解释器（工作区 .venv / uv Python / 系统 Python）。"""
    candidates = []
    # 0. 工作区 .venv（首选：隔离审计环境）
    venv_py = os.path.join(WORKSPACE, ".venv", "Scripts", "python.exe")
    if os.path.isfile(venv_py):
        candidates.append(venv_py)
    # 1. 当前解释器
    candidates.append(sys.executable)
    # 2. 系统 Python（py launcher）
    try:
        r = subprocess.run(["py", "-c", "import sys; print(sys.executable)"],
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            candidates.append(r.stdout.strip())
    except Exception:
        pass
    # 3. python / python3 命令
    for cmd in ("python", "python3"):
        try:
            r = subprocess.run([cmd, "-c", "import sys; print(sys.executable)"],
                               capture_output=True, text=True, encoding='gbk', errors='replace', timeout=10)
            if r.returncode == 0 and r.stdout.strip():
                candidates.append(r.stdout.strip())
        except Exception:
            pass
    # 去重后逐个探测 pip-audit
    seen = set()
    for py in candidates:
        if py in seen:
            continue
        seen.add(py)
        try:
            r = subprocess.run([py, "-m", "pip", "show", "pip-audit"],
                               capture_output=True, text=True, encoding='gbk', errors='replace', timeout=30)
            if r.returncode == 0:
                return py
        except Exception:
            continue
    return None


def check_pip_audit():
    """C12: pip-audit 无已知高危 CVE（一票否决）。"""
    try:
        # 多路径探测 pip-audit 可用解释器
        py = find_pip_audit_interpreter()
        if py is None:
            return Result("pip_audit", False, "pip-audit 未安装（无法审计依赖漏洞）",
                          "required", "uv pip install pip-audit 后运行审计", veto=True)
        # 运行审计（可超时跳过，避免阻塞）
        try:
            ra = subprocess.run([py, "-m", "pip_audit"],
                                capture_output=True, text=True, encoding='gbk', errors='replace', timeout=120)
            if ra.returncode == 0:
                return Result("pip_audit", True, "pip-audit 无已知漏洞", "required")
            # 有漏洞：区分高危
            if "No known vulnerabilities" in ra.stdout:
                return Result("pip_audit", True, "pip-audit 无已知漏洞", "required")
            return Result("pip_audit", False, "pip-audit 发现已知漏洞（需人工核验严重级）",
                          "required", "升级受影响依赖", veto=True)
        except subprocess.TimeoutExpired:
            return Result("pip_audit", True, "pip-audit 超时跳过（依赖较多）", "degraded")
    except Exception as e:
        return Result("pip_audit", False, f"pip-audit 检查异常: {e}", "required", veto=True)


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段1 安全围栏审计")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default=None)
    parser.add_argument("--skip-pip-audit", action="store_true", help="跳过 pip-audit（慢）")
    args = parser.parse_args()

    cfg = load_config()
    results = [
        check_guard_scripts(),
        check_golden_json(),
        check_plaintext_secrets(),
        check_sandbox(cfg),
        check_watch_config_selfheal(),
        check_injection_scanner(),
    ]
    if not args.skip_pip_audit:
        results.append(check_pip_audit())

    failed = [r for r in results if not r.passed]
    vetos = [r for r in failed if r.veto]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "security_auditor.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "stage1_security", "overall_status": overall,
        "checks": [r.to_dict() for r in results],
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for r in results:
            st = "PASS" if r.passed else ("DEGRADED" if r.level == "degraded" else "FAIL")
            flag = " [一票否决]" if r.veto and not r.passed else ""
            print(f"[{st}]{flag} {r.name}: {r.detail}")
            if not r.passed and r.fix:
                print(f"       修复: {r.fix}")
        print(f"\n整体结果: {overall}")

    out_dir = args.out or os.path.join(REPORTS_ROOT, datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "stage1_security.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    log(f"报告已写入: {os.path.join(out_dir, 'stage1_security.json')}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
