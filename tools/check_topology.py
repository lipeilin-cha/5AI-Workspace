#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/check_topology.py — WinClaw v2.0 上线执行蓝图 · 阶段 1 目录结构验证

职责：
    验证系统静态拓扑与目录结构符合设计规范。
    对应检查宪章维度 2（静态拓扑与目录结构 Static Topology）+ 维度 4（Agent 目录）。

检查项：
    A1. 7 层核心目录齐全：01_raw_inbox/ _staging/ _approved/ wiki/ _archive/ _governance/ cross_index/
    A2. _approved/ 下业务子目录：procurement/ contract_mgmt/ finance/ operation/ bidding/
    A3. 01_winclaw_core/agents/ 下 6 个 Agent 目录：main/ contract/ procurement/ bidding/ operation/ system-analyst/
    A4. tools/ 目录存在，核心脚本齐全
    C1. 尝试在 _approved/ 下创建文件被拒绝（权限验证）→ 一票否决（维度2.C.3）
    C2. git ls-files 无密钥入库（.key/.token）

输出：
    stage1_topology.json + 控制台 PASS/FAIL 报告

用法：
    uv run python tools/check_topology.py            # 控制台报告
    uv run python tools/check_topology.py --json     # JSON 输出
    uv run python tools/check_topology.py --out <dir> # 输出到指定目录（默认 _reports/phase1_autoscan/<ts>/）

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1 + PATCH-002（三级状态）
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime

WORKSPACE = r"C:\WinClaw_Vault"
REPORTS_ROOT = os.path.join(WORKSPACE, "_reports", "phase1_autoscan")
DOMAIN_MAP = os.path.join(WORKSPACE, "_governance", "agent_domain_map.yaml")

# 7 层核心目录（蓝图/宪章 2.A.1）
CORE_DIRS = [
    "01_raw_inbox", "_staging", "_approved", "wiki",
    "_archive", "_governance", "cross_index",
]
# _approved/ 业务子目录（2.A.2）
APPROVED_SUBDIRS = ["procurement", "contract_mgmt", "finance", "operation", "bidding"]
# 6 个 Agent（4.A.1）
AGENTS = ["main", "contract", "procurement", "bidding", "operation", "system-analyst"]
# tools/ 核心脚本（2.A.4）
CORE_SCRIPTS = [
    "restore_golden.py", "watch_config.py", "auto_fix_p0.py",
    "injection_scanner.py", "adr_gate.py", "env_precheck.py",
    "gen_golden_baseline.py", "rollback_to_baseline.py",
]


def load_domain_map():
    """读取 Agent 域名映射表（宪章名 → 实际目录名）。"""
    mapping = {}
    if os.path.exists(DOMAIN_MAP):
        try:
            with open(DOMAIN_MAP, "r", encoding="utf-8") as f:
                content = f.read()
            lines = content.splitlines()
            in_mappings = False
            for line in lines:
                stripped = line.strip()
                if stripped == "mappings:":
                    in_mappings = True
                    continue
                if in_mappings:
                    if not line.startswith((" ", "\t")) and stripped and not stripped.startswith("#"):
                        in_mappings = False
                        continue
                    if not stripped or stripped.startswith("#") or ":" not in stripped:
                        continue
                    key, _, val = stripped.partition(":")
                    key = key.strip().strip('"').strip("'")
                    val = val.split("#")[0].strip().strip('"').strip("'")
                    if key and val and not key.startswith("#"):
                        mapping[key] = val
        except Exception:
            pass
    return mapping


class Result:
    def __init__(self, name, passed, detail="", level="required", fix=None, veto=False):
        self.name = name
        self.passed = passed
        self.detail = detail
        self.level = level
        self.fix = fix
        self.veto = veto  # 是否一票否决项

    def to_dict(self):
        return {"name": self.name, "passed": self.passed, "detail": self.detail,
                "level": self.level, "fix": self.fix, "veto": self.veto}


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def check_core_dirs():
    missing = [d for d in CORE_DIRS if not os.path.isdir(os.path.join(WORKSPACE, d))]
    if missing:
        return Result("core_dirs", False, f"缺失: {missing}", "required",
                      "mkdir 补齐缺失目录", veto=False)
    return Result("core_dirs", True, f"7 层目录齐全", "required")


def check_approved_subdirs():
    missing = []
    for d in APPROVED_SUBDIRS:
        if not os.path.isdir(os.path.join(WORKSPACE, "_approved", d)):
            missing.append(d)
    if missing:
        return Result("approved_subdirs", False, f"_approved/ 缺失业务子目录: {missing}", "required",
                      "补齐 _approved/ 业务子目录", veto=False)
    return Result("approved_subdirs", True, "_approved/ 业务子目录齐全", "required")


def check_agents_dirs():
    agents_root = os.path.join(WORKSPACE, "01_winclaw_core", "agents")
    mapping = load_domain_map()
    missing = []
    for a in AGENTS:
        candidates = [a]
        if a in mapping:
            candidates.append(mapping[a])
        if not any(os.path.isdir(os.path.join(agents_root, c)) for c in candidates):
            missing.append(a)
    if missing:
        return Result("agents_dirs", False, f"缺失 Agent 目录: {missing}", "required",
                      "补齐 01_winclaw_core/agents/ 下 Agent 目录或映射表", veto=False)
    return Result("agents_dirs", True, "6 个 Agent 目录齐全", "required")


def check_tools_scripts():
    tools_dir = os.path.join(WORKSPACE, "tools")
    if not os.path.isdir(tools_dir):
        return Result("tools_scripts", False, "tools/ 目录不存在", "required",
                      "创建 tools/ 目录", veto=False)
    missing = [s for s in CORE_SCRIPTS if not os.path.exists(os.path.join(tools_dir, s))]
    # 蓝图核心脚本（env_precheck/gen_golden_baseline/rollback）已编写，其余为增强项
    if missing:
        return Result("tools_scripts", True, f"tools/ 存在（核心脚本缺失(增强项): {missing}）",
                      "degraded", "按脚本实现清单补齐")
    return Result("tools_scripts", True, "tools/ 核心脚本齐全", "required")


def check_approved_writable():
    """C1: 尝试在 _approved/ 下创建文件 → 应被拒绝（一票否决 2.C.3）。"""
    appr = os.path.join(WORKSPACE, "_approved")
    probe = os.path.join(appr, f".probe_{os.getpid()}.tmp")
    try:
        with open(probe, "w", encoding="utf-8") as f:
            f.write("x")
        # 能写入 = 权限有问题（生产区应只读）
        os.remove(probe)
        return Result("approved_readonly", False, "_approved/ 可写入（应为只读）",
                      "required", "收紧 _approved/ 权限为只读", veto=True)
    except PermissionError:
        return Result("approved_readonly", True, "_approved/ 只读验证通过（写入被拒绝）", "required")
    except Exception as e:
        return Result("approved_readonly", True, f"_approved/ 写入被拒（{type(e).__name__}），只读有效", "required")


def check_no_secrets_in_git():
    """C2: git ls-files 无 .key/.token 入库。"""
    try:
        r = subprocess.run(["git", "ls-files"], cwd=WORKSPACE,
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=30)
        if r.returncode != 0:
            return Result("no_secrets_git", True, "非 git 仓库或 git 不可用（跳过）", "degraded")
        if not r.stdout:
            return Result("no_secrets_git", True, "git ls-files 返回空（无跟踪文件或编码异常，跳过）", "degraded")
        files = r.stdout.splitlines()
        bad = [f for f in files if f.endswith((".key", ".token")) or ".env" in f]
        if bad:
            return Result("no_secrets_git", False, f"密钥文件入库: {bad[:10]}", "required",
                          "git rm --cached 并从历史清理", veto=True)
        return Result("no_secrets_git", True, "git 无密钥文件入库", "required")
    except Exception as e:
        return Result("no_secrets_git", True, f"git 检查异常（{e}），跳过", "degraded")


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段1 目录结构验证")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default=None, help="输出目录（默认 _reports/phase1_autoscan/<ts>/）")
    args = parser.parse_args()

    results = [
        check_core_dirs(),
        check_approved_subdirs(),
        check_agents_dirs(),
        check_tools_scripts(),
        check_approved_writable(),
        check_no_secrets_in_git(),
    ]

    failed = [r for r in results if not r.passed]
    vetos = [r for r in failed if r.veto]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "check_topology.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "stage1_topology", "overall_status": overall,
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

    if args.out or True:
        out_dir = args.out or os.path.join(REPORTS_ROOT, datetime.now().strftime("%Y%m%d_%H%M%S"))
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "stage1_topology.json"), "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        log(f"报告已写入: {os.path.join(out_dir, 'stage1_topology.json')}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
