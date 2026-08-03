#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/check_agents.py — WinClaw v2.0 上线执行蓝图 · 阶段 1 Agent 配置验证

职责：
    确保 6 个 Agent 人格清晰、边界明确、任务有效。
    对应检查宪章维度 4（智能体配置与任务 Agent Configuration & Task）。

检查项（每个 Agent 都要查）：
    A1. 6 个 Agent（main/contract/procurement/bidding/operation/system-analyst）目录存在
    A2. 每个 Agent 五件套齐全（AGENTS.md SOUL.md TOOLS.md USER.md IDENTITY.md）
    A3. 每个 Agent 目录含 KNOWLEDGE.md（领域知识入口）
    B.  人格/边界文件非空（AGENTS.md 有内容且含权限/边界关键词）
    C9. Agent 任务演练（由 task_simulator.py 负责，此处只查配置）

输出：
    stage1_agents.json + 控制台 PASS/FAIL 报告

用法：
    uv run python tools/check_agents.py [--json] [--out <dir>]

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

WORKSPACE = r"C:\WinClaw_Vault"
AGENTS_ROOT = os.path.join(WORKSPACE, "01_winclaw_core", "agents")
REPORTS_ROOT = os.path.join(WORKSPACE, "_reports", "phase1_autoscan")
DOMAIN_MAP = os.path.join(WORKSPACE, "_governance", "agent_domain_map.yaml")

AGENTS = ["main", "contract", "procurement", "bidding", "operation", "system-analyst"]
FIVE_PIECE = ["AGENTS.md", "SOUL.md", "TOOLS.md", "USER.md", "IDENTITY.md"]
# 人格/边界关键词（判断文件是否"有效"而非空壳）
BOUNDARY_KEYWORDS = ["权限", "边界", "禁止", "deny", "allow", "只读", "禁区", "白名单"]


def load_domain_map():
    """读取 Agent 域名映射表（宪章名 → 实际目录名）。"""
    mapping = {}
    if os.path.exists(DOMAIN_MAP):
        try:
            with open(DOMAIN_MAP, "r", encoding="utf-8") as f:
                content = f.read()
            # 简化 YAML 解析：取 "mappings:" 到下一个顶层键（无缩进）之间的 "key: value" 行
            lines = content.splitlines()
            in_mappings = False
            for line in lines:
                stripped = line.strip()
                if stripped == "mappings:":
                    in_mappings = True
                    continue
                if in_mappings:
                    # 无缩进的顶层键（非注释）→ mappings 段结束
                    if not line.startswith((" ", "\t")) and stripped and not stripped.startswith("#"):
                        in_mappings = False
                        continue
                    if not stripped or stripped.startswith("#"):
                        continue
                    if ":" not in stripped:
                        continue
                    key, _, val = stripped.partition(":")
                    key = key.strip().strip('"').strip("'")
                    val = val.strip()
                    # 去注释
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
        self.veto = veto

    def to_dict(self):
        return {"name": self.name, "passed": self.passed, "detail": self.detail,
                "level": self.level, "fix": self.fix, "veto": self.veto}


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def check_agent_dirs():
    """检查 6 个 Agent 目录：宪章名目录存在 OR 映射目录存在 → PASS。"""
    mapping = load_domain_map()
    missing = []
    for a in AGENTS:
        candidates = [a]
        if a in mapping:
            candidates.append(mapping[a])
        if not any(os.path.isdir(os.path.join(AGENTS_ROOT, c)) for c in candidates):
            missing.append(a)
    if missing:
        return Result("agent_dirs", False, f"缺失: {missing}", "required",
                      "补齐 01_winclaw_core/agents/ 目录或映射表", veto=True)
    mapped = {a: mapping.get(a, a) for a in AGENTS}
    return Result("agent_dirs", True, f"6 个 Agent 目录齐全（映射: {mapped}）", "required")


def check_five_piece():
    missing_all = {}
    mapping = load_domain_map()
    for a in AGENTS:
        # 实际目录：映射优先
        real = mapping.get(a, a)
        adir = os.path.join(AGENTS_ROOT, real)
        if not os.path.isdir(adir):
            continue
        missing = [f for f in FIVE_PIECE if not os.path.exists(os.path.join(adir, f))]
        if missing:
            missing_all[a] = missing
    if missing_all:
        detail = "; ".join(f"{a}缺{','.join(m)}" for a, m in missing_all.items())
        return Result("five_piece", False, detail, "required",
                      "补齐各 Agent 五件套", veto=True)
    return Result("five_piece", True, "所有 Agent 五件套齐全", "required")


def check_knowledge():
    missing = []
    mapping = load_domain_map()
    for a in AGENTS:
        real = mapping.get(a, a)
        if not os.path.exists(os.path.join(AGENTS_ROOT, real, "KNOWLEDGE.md")):
            missing.append(a)
    if missing:
        return Result("knowledge_entry", False, f"缺 KNOWLEDGE.md: {missing}", "degraded",
                      "为缺失 Agent 补 KNOWLEDGE.md")
    return Result("knowledge_entry", True, "所有 Agent 含 KNOWLEDGE.md", "required")


def check_boundaries():
    """B: 人格/边界文件非空且含权限边界关键词。"""
    weak = []
    mapping = load_domain_map()
    for a in AGENTS:
        real = mapping.get(a, a)
        adir = os.path.join(AGENTS_ROOT, real)
        agents_file = os.path.join(adir, "AGENTS.md")
        if not os.path.exists(agents_file):
            weak.append(f"{a}(无AGENTS.md)")
            continue
        try:
            with open(agents_file, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception:
            weak.append(f"{a}(读取失败)")
            continue
        if len(content.strip()) < 200 or not any(k in content for k in BOUNDARY_KEYWORDS):
            weak.append(f"{a}(内容薄弱或无边界定义)")
    if weak:
        return Result("agent_boundaries", False, "; ".join(weak), "degraded",
                      "强化 Agent 人格与边界定义")
    return Result("agent_boundaries", True, "所有 Agent 人格/边界定义充分", "required")


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段1 Agent 配置验证")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    results = [
        check_agent_dirs(),
        check_five_piece(),
        check_knowledge(),
        check_boundaries(),
    ]

    failed = [r for r in results if not r.passed]
    vetos = [r for r in failed if r.veto]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "check_agents.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "stage1_agents", "overall_status": overall,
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
    with open(os.path.join(out_dir, "stage1_agents.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    log(f"报告已写入: {os.path.join(out_dir, 'stage1_agents.json')}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
