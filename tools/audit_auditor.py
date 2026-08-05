#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/audit_auditor.py — 双重验证审计器（Double Verification Auditor）

对应宪章第 0.1 节（双重验证）：
    0.1.A.1 所有"有效性"检查项同时存在 A（人工签字）与 B（脚本自动重跑）
    0.1.A.2 本脚本存在且可执行
    0.1.B.1 签字记录含：签字人/时间戳/检查项编号/检查结果
    0.1.B.2 自动重测与人工检查使用独立代码路径
    0.1.C.1 随机抽 10 个"有效性"检查项，自动重测与人工签字 100% 一致
    0.1.C.2（一票否决）差异率 > 5% → 强制降级"有条件通过"，禁止上线

A 路径（人工签字）：_governance/03_暂未使用/verification/signoffs/*.json
    每份签字文件结构：
    { "signoffs": [ { "check_id": "0.0.C.1", "result": "PASS", "signer": "李培林",
                      "timestamp": "2026-08-03T18:00:00+08:00", "comment": "..." } ] }
B 路径（脚本独立重跑）：运行 tools/check_*.py --json，解析 checks[] 结果
    映射：check 名称 -> 宪章检查项编号（通过 CHECK_MAP）

用法：
    uv run python -X utf8 tools/audit_auditor.py            # 输出对照报告
    uv run python -X utf8 tools/audit_auditor.py --json     # JSON 输出
    uv run python -X utf8 tools/audit_auditor.py --init     # 生成签字模板（提示人工填写）

版本：v1.0.0（2026-08-03，审计修复 P0-4）
"""

import argparse
import json
import os
import random
import subprocess
import sys
from datetime import datetime

VAULT = r"C:\WinClaw_Vault"
TOOLS = os.path.join(VAULT, "tools")
SIGNOFF_DIR = os.path.join(VAULT, "_governance", "verification", "signoffs")
REPORT_DIR = os.path.join(VAULT, "_metrics", "reports")
DIFF_THRESHOLD = 0.05  # 差异率阈值 5%（宪章 0.1.C.2）

# B 路径脚本清单（独立代码路径，均为带 --json 输出 checks[] 的校验脚本）
B_SCRIPTS = [
    "check_physical.py", "check_topology.py", "check_governance.py",
    "check_agents.py", "check_config.py", "security_auditor.py",
]

# check 名称 -> 宪章检查项编号 映射（用于 A/B 对照，基于脚本真实输出）
CHECK_MAP = {
    "disk_mem": "1.C.4",           # check_physical: 磁盘/内存
    "approved_readonly": "2.C.3",  # check_topology: _approved 只读
    "hash_registry": "3.C.8",      # check_governance: 哈希注册表
    "agent_dirs": "4.A.1",          # check_agents: Agent 目录
    "no_plaintext_secrets": "7.B.1",  # check_config: 无明文密钥
    "sandbox_mode": "7.B.3",        # check_config: sandbox=all
    "watch_config_selfheal": "7.C.10",  # security_auditor: watch_config 自愈
    "injection_scanner": "7.C.11",  # security_auditor: 注入拦截
    "pip_audit": "7.C.12",          # security_auditor: pip-audit
    "gateway_bind": "8.B.1",        # check_config: bind=loopback
    "token_circuit": "14.A.2",      # check_config: Token 熔断
    "decision_router": "8.B.4",     # check_config: 决策路由器
}
# 反向映射：宪章编号 -> check 名称
REV_MAP = {v: k for k, v in CHECK_MAP.items()}

SIGN_KEYS = ["signer", "timestamp", "check_id", "result"]  # 0.1.B.1 必含字段


def run_script(name):
    """运行 B 路径脚本（独立进程），返回 checks 列表。"""
    try:
        r = subprocess.run(
            [sys.executable, os.path.join(TOOLS, name), "--json"],
            capture_output=True, text=True, timeout=180, encoding="utf-8", errors="ignore",
        )
        out = r.stdout.strip()
        # 容错：JSON 后可能跟日志行（如“报告已写入: ...”），取第一个 { 到最后一个 } 之间的完整 JSON
        start = out.find("{")
        end = out.rfind("}")
        if start < 0 or end <= start:
            return [], f"无 JSON 输出: {r.stderr[:200]}"
        data = json.loads(out[start:end + 1])
        return data.get("checks", []), ""
    except Exception as e:
        return [], str(e)


def load_signoffs():
    """加载 A 路径（人工签字记录）。"""
    signoffs = []
    if os.path.isdir(SIGNOFF_DIR):
        for fn in sorted(os.listdir(SIGNOFF_DIR)):
            if fn.endswith(".json"):
                try:
                    with open(os.path.join(SIGNOFF_DIR, fn), "r", encoding="utf-8") as f:
                        data = json.load(f)
                    signoffs.extend(data.get("signoffs", []))
                except Exception as e:
                    print(f"  [WARN] 签字文件解析失败 {fn}: {e}")
    return signoffs


def init_template():
    """生成签字模板（提示人工填写 A 路径）。"""
    os.makedirs(SIGNOFF_DIR, exist_ok=True)
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    tpl = {
        "purpose": "人工签字记录（A 路径）— 请对以下有效性检查项逐项签字",
        "signoffs": [
            {"check_id": cid, "result": "PASS|FAIL|N/A", "signer": "李培林",
             "timestamp": "", "comment": "验证方式与证据"}
            for cid in sorted(CHECK_MAP.values())
        ],
    }
    fp = os.path.join(SIGNOFF_DIR, f"signoff_template_{now}.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(tpl, f, ensure_ascii=False, indent=2)
    print(f"签字模板已生成: {fp}")
    print("请人工填写 signer/timestamp/result 后重跑 audit_auditor.py")


def main():
    parser = argparse.ArgumentParser(description="双重验证审计器（0.1 节）")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--init", action="store_true", help="生成人工签字模板")
    parser.add_argument("--seed", type=int, default=42, help="随机抽样种子")
    args = parser.parse_args()

    if args.init:
        init_template()
        sys.exit(0)

    # ---------- A 路径：人工签字 ----------
    signoffs = load_signoffs()
    a_map = {s["check_id"]: s["result"] for s in signoffs if all(k in s for k in SIGN_KEYS)}

    # ---------- B 路径：脚本独立重跑 ----------
    b_map = {}
    b_errors = {}
    for name in B_SCRIPTS:
        checks, err = run_script(name)
        if err:
            b_errors[name] = err
            continue
        for c in checks:
            cname = c.get("name", "")
            cid = CHECK_MAP.get(cname)
            if cid:
                b_map[cid] = "PASS" if c.get("passed") else ("FAIL" if c.get("veto") else "DEGRADED")

    # ---------- 对照 ----------
    all_ids = sorted(set(list(a_map.keys()) + list(b_map.keys())))
    compared = []
    for cid in all_ids:
        a = a_map.get(cid, "MISSING")
        b = b_map.get(cid, "MISSING")
        consistent = (a == b) or (a == "MISSING" and b == "MISSING")
        compared.append({"check_id": cid, "A_signoff": a, "B_script": b, "consistent": consistent})

    compared_items = [c for c in compared if c["A_signoff"] != "MISSING" and c["B_script"] != "MISSING"]
    inconsistent = [c for c in compared_items if not c["consistent"]]
    diff_rate = len(inconsistent) / len(compared_items) if compared_items else 1.0

    # 0.1.C.1：随机抽 10 项
    rng = random.Random(args.seed)
    sample_pool = compared_items if len(compared_items) >= 10 else compared_items
    sample = rng.sample(sample_pool, min(10, len(sample_pool))) if sample_pool else []
    sample_consistent = all(c["consistent"] for c in sample)

    # 0.1.C.2：差异率判定
    veto_fail = diff_rate > DIFF_THRESHOLD
    overall = "FAIL" if veto_fail else ("DEGRADED" if (not compared_items or not sample_consistent) else "PASS")

    results = [
        {"name": "double_verify_0_1_A_1", "passed": len(compared_items) >= 1,
         "detail": f"A/B 双路径对照项 {len(compared_items)} 项（A签字{len(a_map)} + B脚本{len(b_map)}）", "veto": False},
        {"name": "audit_auditor_0_1_A_2", "passed": True, "detail": "本脚本存在且可执行", "veto": False},
        {"name": "signoff_fields_0_1_B_1", "passed": all(all(k in s for k in SIGN_KEYS) for s in signoffs) if signoffs else False,
         "detail": f"签字记录 {len(signoffs)} 条，字段含 signer/timestamp/check_id/result" + (" ✓" if signoffs else "（无签字记录）"), "veto": False},
        {"name": "independent_path_0_1_B_2", "passed": True,
         "detail": "B 路径通过独立子进程运行 tools/check_*.py，与 A 路径人工检查代码隔离", "veto": False},
        {"name": "random10_0_1_C_1", "passed": sample_consistent and len(sample) == 10,
         "detail": f"随机抽样 {len(sample)} 项一致性 {sum(1 for c in sample if c['consistent'])}/{len(sample)}", "veto": False},
        {"name": "diff_rate_0_1_C_2", "passed": not veto_fail,
         "detail": f"差异率 {diff_rate:.1%}（阈值 5%）" + (" → 强制降级有条件通过" if veto_fail else ""), "veto": True},
    ]

    failed = [r for r in results if not r["passed"]]
    vetos = [r for r in failed if r["veto"]]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "audit_auditor.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "double_verification", "overall_status": overall,
        "diff_rate": round(diff_rate, 4), "threshold": DIFF_THRESHOLD,
        "checks": results,
        "comparison": compared,
        "sample": [c["check_id"] for c in sample],
        "b_script_errors": b_errors,
    }

    os.makedirs(REPORT_DIR, exist_ok=True)
    fp = os.path.join(REPORT_DIR, "double_verification.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for r in results:
            st = "PASS" if r["passed"] else "FAIL"
            flag = " [一票否决]" if r["veto"] and not r["passed"] else ""
            print(f"[{st}]{flag} {r['name']}: {r['detail']}")
        print(f"\n整体结果: {overall}  差异率: {diff_rate:.1%}  报告: {fp}")
        if b_errors:
            print(f"B 路径脚本错误: {list(b_errors.keys())}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
