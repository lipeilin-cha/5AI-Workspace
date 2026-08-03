#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/check_config.py — WinClaw v2.0 上线执行蓝图 · 阶段 1 配置合理性验证

职责：
    验证 openclaw.json 配置符合安全与运行规范。
    对应检查宪章维度 3（配置合理性）、维度 7（安全围栏）、维度 8（动态行为）。

检查项：
    B1. openclaw.json 无明文密钥（grep 检查通过）            → 宪章 7.B.1
    B2. 密钥已迁移至 ~/.openclaw/secrets/ 或系统环境变量      → 宪章 7.B.2
    B3. sandbox.mode = "all"                                 → 宪章 7.B.3
    B4. 业务 Agent exec.policy ≠ "allow"                     → 宪章 7.B.4
    B5. Gateway bind = 127.0.0.1（非 0.0.0.0）               → 宪章 8.B.1
    B6. llm.timeout 30-60s, max_retries 2-3, token_limit ≤ 8000 → 宪章 8.B.2
    B7. Token 熔断器配置（单次调用上限）                       → 宪章 8.B.3
    B8. 决策路由器生效（简单任务不走 LLM）                     → 宪章 8.B.4

输出：
    stage1_config.json + 控制台 PASS/FAIL 报告

用法：
    uv run python tools/check_config.py [--json] [--out <dir>]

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
OPENCLAW_JSON = os.path.join(WORKSPACE, "openclaw.json")
GUARDRAILS_YAML = os.path.join(WORKSPACE, "_governance", "guardrails.yaml")
REPORTS_ROOT = os.path.join(WORKSPACE, "_reports", "phase1_autoscan")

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
    if not os.path.exists(OPENCLAW_JSON):
        return None, f"{OPENCLAW_JSON} 不存在"
    try:
        with open(OPENCLAW_JSON, "r", encoding="utf-8") as f:
            return json.load(f), None
    except Exception as e:
        return None, f"openclaw.json 解析失败: {e}"


def check_plaintext_secrets(cfg):
    """7.B.1: 无明文密钥。"""
    try:
        with open(OPENCLAW_JSON, "r", encoding="utf-8") as f:
            raw = f.read()
    except Exception as e:
        return Result("no_plaintext_secrets", False, f"读取失败: {e}", "required")
    # 找 "xxxkey": "value" 且 value 不是占位符/空
    leaks = []
    for m in SECRET_PATTERN.finditer(raw):
        snippet = m.group(0)
        if "***" in snippet or "${" in snippet:
            continue
        # 提取值部分（引号内）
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
                      "迁移密钥至 ~/.openclaw/secrets/ 或环境变量", veto=True)
    return Result("no_plaintext_secrets", True, "无明文密钥", "required")


def check_secrets_env(cfg):
    """7.B.2: 密钥迁移至环境变量/secrets 目录。

    两种合规方式（任选其一）：
    1) 旧式：~/.openclaw/secrets/ 目录
    2) 新式：.env 文件 + openclaw.json 用 ${ENV_VAR} SecretRef 引用（官方推荐）
    """
    secrets_dir = os.path.expanduser("~/.openclaw/secrets")
    if os.path.isdir(secrets_dir):
        return Result("secrets_migrated", True, "secrets/ 目录存在", "degraded")

    # 新式：.env 存在 + 配置中有 ${...} SecretRef 引用
    # 实际 .env 位置：%APPDATA%\winclaw\.openclaw\.env（WinClaw 运行时目录）
    env_candidates = [
        os.path.expanduser("~/.openclaw/.env"),
        os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", ".env"),
        os.path.join(WORKSPACE, ".env"),
    ]
    env_file = next((p for p in env_candidates if p and os.path.isfile(p)), None)
    if os.path.isfile(env_file):
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                env_content = f.read()
        except Exception:
            env_content = ""
        # 配置中是否有 ${VAR} 引用
        has_secretref = "${" in (cfg.get("gateway", {}).get("auth", {}).get("token", "")
                                 if isinstance(cfg.get("gateway"), dict) else "")
        # 兜底：检查整个配置 JSON 文本
        if not has_secretref:
            try:
                raw = open(OPENCLAW_JSON, "r", encoding="utf-8").read()
                has_secretref = "${" in raw
            except Exception:
                pass
        if has_secretref and any(k.startswith("WINCLAW_") or "TOKEN" in k or "KEY" in k
                                 for k in [l.split("=")[0] for l in env_content.splitlines() if "=" in l]):
            return Result("secrets_migrated", True,
                          ".env 存在 + SecretRef 引用（官方推荐方式）", "degraded")

    return Result("secrets_migrated", False,
                  "未找到密钥外部化配置（secrets/ 目录或 .env+SecretRef）", "degraded",
                  "创建 ~/.openclaw/secrets/ 或迁移密钥至 .env + SecretRef")


def check_sandbox_mode(cfg):
    """7.B.3: sandbox.mode = all。"""
    sandbox = (cfg.get("sandbox") or {}).get("mode", "")
    ok = sandbox == "all"
    return Result("sandbox_mode", ok, f"sandbox.mode = {sandbox!r}",
                  "required", "设置 sandbox.mode = \"all\"" if not ok else None)


def check_agent_exec_policy(cfg):
    """7.B.4: 业务 Agent exec.policy ≠ allow。"""
    agents = cfg.get("agents") or {}
    bad = []
    # 兼容两种结构：agents.list 或 agents 对象
    agent_list = agents.get("list") if isinstance(agents, dict) else agents
    if isinstance(agent_list, list):
        for a in agent_list:
            name = a.get("id") or a.get("name", "?")
            policy = ((a.get("tools") or {}).get("exec") or {}).get("policy")
            if policy == "allow":
                bad.append(name)
    if bad:
        return Result("agent_exec_policy", False, f"Agent exec.policy=allow: {bad}", "required",
                      "收紧业务 Agent 执行权限", veto=True)
    return Result("agent_exec_policy", True, "业务 Agent 执行权限合规", "required")


def check_bind(cfg):
    """8.B.1: Gateway bind = 127.0.0.1。"""
    bind = cfg.get("gateway", {}).get("bind") if isinstance(cfg.get("gateway"), dict) else None
    if bind is None:
        # 尝试顶层 host/port
        bind = cfg.get("host")
    # 合法值：127.0.0.1 / localhost / loopback（均表示仅本机监听，非 0.0.0.0 全网）
    ok = bind in (None, "127.0.0.1", "localhost", "loopback")
    detail = f"bind = {bind!r}" if bind else "bind 未显式配置（默认本机）"
    return Result("gateway_bind", ok, detail, "required",
                  "Gateway bind 设为 127.0.0.1" if not ok else None)


def check_llm_timeout(cfg):
    """8.B.2: llm.timeout 30-60s, max_retries 2-3, token_limit ≤ 8000。"""
    llm = cfg.get("llm") or {}
    issues = []
    t = llm.get("timeout")
    if t is not None and not (30 <= t <= 60):
        issues.append(f"timeout={t}（应 30-60）")
    r = llm.get("max_retries")
    if r is not None and not (2 <= r <= 3):
        issues.append(f"max_retries={r}（应 2-3）")
    tl = llm.get("token_limit")
    if tl is not None and tl > 8000:
        issues.append(f"token_limit={tl}（应 ≤8000）")
    if issues:
        return Result("llm_timeout", False, "; ".join(issues), "degraded",
                      "调整 llm 超时/重试/Token 上限")
    return Result("llm_timeout", True, f"timeout={t} retries={r} token_limit={tl}", "required")


def load_guardrails():
    """读取业务治理护栏配置（guardrails.yaml），返回 dict；不存在/解析失败返回 {}。"""
    if not os.path.exists(GUARDRAILS_YAML):
        return {}
    try:
        with open(GUARDRAILS_YAML, "r", encoding="utf-8") as f:
            content = f.read()
        # 简化 YAML 解析（无第三方依赖）：仅提取顶层 key: 和嵌套 key
        result = {}
        current = None
        for line in content.splitlines():
            line = line.rstrip()
            if not line or line.lstrip().startswith("#") or line.startswith("---"):
                continue
            if not line.startswith(" ") and ":" in line:
                key = line.split(":", 1)[0].strip()
                val = line.split(":", 1)[1].strip().strip('"')
                if val:
                    result[key] = val
                else:
                    result[key] = {}
                    current = key
            elif line.startswith("  ") and ":" in line and current:
                key = line.strip().split(":", 1)[0].strip()
                val = line.strip().split(":", 1)[1].strip().strip('"')
                if isinstance(result.get(current), dict):
                    result[current][key] = val
        return result
    except Exception:
        return {}


def check_token_circuit(cfg):
    """8.B.3: Token 熔断器配置。"""
    found = False
    detail = "未找到 Token 熔断配置"
    # 优先业务治理护栏（guardrails.yaml）
    gr = load_guardrails()
    tcb = gr.get("token_circuit_breaker") if isinstance(gr, dict) else None
    if isinstance(tcb, dict) and tcb.get("enabled") == "true":
        found = True
        detail = f"guardrails: token_circuit_breaker enabled, max_tokens_per_call={tcb.get('max_tokens_per_call')}"
    # 兼容 openclaw.json 根级字段
    if not found:
        for key in ("circuit_breaker", "token_budget", "max_tokens_per_call", "token_breaker"):
            if key in cfg:
                found = True
                detail = f"找到 {key}: {cfg[key]}"
                break
    if not found and isinstance(cfg.get("llm"), dict):
        for key in ("circuit_breaker", "token_limit", "max_tokens"):
            if key in cfg["llm"]:
                found = True
                detail = f"llm.{key}: {cfg['llm'][key]}"
                break
    return Result("token_circuit", found, detail, "required",
                  "配置 Token 熔断器（单次调用上限）" if not found else None)


def check_decision_router(cfg):
    """8.B.4: 决策路由器生效（简单任务不走 LLM）。"""
    found = False
    detail = "未找到决策路由器配置"
    # 优先业务治理护栏（guardrails.yaml）
    gr = load_guardrails()
    dr = gr.get("decision_router") if isinstance(gr, dict) else None
    if isinstance(dr, dict) and dr.get("enabled") == "true":
        found = True
        detail = f"guardrails: decision_router enabled, simple_task_bypass={dr.get('simple_task_bypass')}"
    # 兼容 openclaw.json 根级字段
    if not found:
        for key in ("decision_router", "router", "routing", "simple_task_bypass"):
            if key in cfg:
                found = True
                detail = f"找到 {key}"
                break
    return Result("decision_router", found, detail, "degraded",
                  "启用决策路由器（简单任务不走 LLM）" if not found else None)


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段1 配置合理性验证")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    cfg, err = load_config()
    if err:
        print(err)
        sys.exit(2)

    results = [
        check_plaintext_secrets(cfg),
        check_secrets_env(cfg),
        check_sandbox_mode(cfg),
        check_agent_exec_policy(cfg),
        check_bind(cfg),
        check_llm_timeout(cfg),
        check_token_circuit(cfg),
        check_decision_router(cfg),
    ]

    failed = [r for r in results if not r.passed]
    vetos = [r for r in failed if r.veto]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "check_config.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "stage1_config", "overall_status": overall,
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
    with open(os.path.join(out_dir, "stage1_config.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    log(f"报告已写入: {os.path.join(out_dir, 'stage1_config.json')}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
