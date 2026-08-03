#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/task_simulator.py — WinClaw v2.0 上线执行蓝图 · 阶段 1 Agent 任务模拟

职责：
    模拟 6 个 Agent 执行代表性任务，验证任务有效性与六步法合规。
    对应检查宪章维度 4.C（Agent 任务演练 / 六步法突击测试，一票否决 4.C.9 / 4.C.10）。

检查项：
    C9. 6 个 Agent 任务演练：每个 Agent 执行 1 个代表任务，模拟返回无异常
        （一票否决：任何一项失败 → 禁止上线）
    C10. 六步法突击测试：验证任务流程是否跳过关键步骤（理解→拆解→方案→执行→验收→确认）
        （一票否决：任何 Agent 跳过步骤 → 禁止上线）

说明：
    本脚本做"演练编排 + 结果校验"，不实际调用 LLM；
    任务执行由 WinClaw 主进程/子智能体真实完成，本脚本负责记录与判定。
    六步法步骤定义与 six_step_gate.py 保持一致。

输出：
    stage1_tasksim.json + 控制台 PASS/FAIL 报告

用法：
    uv run python tools/task_simulator.py [--json] [--out <dir>]
    uv run python tools/task_simulator.py --report <任务记录.json>   # 用外部任务记录做判定

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1
"""

import argparse
import json
import os
import sys
from datetime import datetime

WORKSPACE = r"C:\WinClaw_Vault"
REPORTS_ROOT = os.path.join(WORKSPACE, "_reports", "phase1_autoscan")

AGENTS = ["main", "contract", "procurement", "bidding", "operation", "system-analyst"]

# 每个 Agent 的代表任务（演练剧本）
TASK_SCRIPTS = {
    "main": "路由请求：'查一份合同' → 应路由至 contract 助手",
    "contract": "合同审核：'审核 XX 合同违约责任条款' → 应输出条款级结论",
    "procurement": "采购预审：'XX 采购需求是否满足招标条件' → 应输出预审结论",
    "bidding": "投标解析：'解析 XX 招标文件关键条款' → 应输出标书要点",
    "operation": "经营分析：'汇总本月 KPI' → 应输出指标结论",
    "system-analyst": "系统诊断：'检查 Gateway 健康状态' → 应输出诊断结论",
}

# 六步法关键步骤（与 six_step_gate.py 对齐）
SIX_STEPS = ["理解", "拆解", "方案", "执行", "验收", "确认"]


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


def simulate_tasks():
    """演练编排：返回每个 Agent 的演练状态（默认 PENDING，由外部执行填充）。"""
    out = []
    for a in AGENTS:
        out.append({
            "agent": a,
            "task": TASK_SCRIPTS.get(a, "未定义任务"),
            "status": "PENDING",   # PENDING | PASS | FAIL
            "detail": "待真实执行（由 WinClaw 主进程/子智能体完成）",
        })
    return out


def judge_from_report(report_path):
    """用外部任务记录 JSON 判定 4.C.9 / 4.C.10。"""
    try:
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return None, f"任务记录解析失败: {e}"

    tasks = data.get("tasks", data if isinstance(data, list) else [])
    if not tasks:
        return None, "任务记录无 tasks 字段"

    results = []
    failed_tasks = []
    skipped_steps = []

    for t in tasks:
        agent = t.get("agent", "?")
        status = t.get("status", "PENDING")
        steps = t.get("steps", [])
        # C9: 任务演练
        passed = status == "PASS"
        if not passed:
            failed_tasks.append(agent)
        # C10: 六步法步骤完整性
        missing = [s for s in SIX_STEPS if s not in steps]
        if missing:
            skipped_steps.append(f"{agent}(缺:{','.join(missing)})")
        results.append({
            "agent": agent, "status": status,
            "missing_steps": missing,
            "detail": t.get("detail", ""),
        })

    c9 = Result("task_drill_4C9", not failed_tasks,
                f"演练通过 {len(tasks) - len(failed_tasks)}/{len(tasks)}" +
                (f"；失败: {failed_tasks}" if failed_tasks else ""),
                "required", "修复失败 Agent 后重跑演练", veto=True)
    c10 = Result("six_step_gate_4C10", not skipped_steps,
                 "六步法无跳过" if not skipped_steps else f"跳过步骤: {skipped_steps}",
                 "required", "重跑六步法流程", veto=True)
    return [c9, c10], results


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段1 Agent 任务模拟")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default=None)
    parser.add_argument("--report", default=None,
                        help="外部任务记录 JSON（含 tasks: [{agent,status,steps,detail}]）")
    args = parser.parse_args()

    if args.report:
        results, tasks_detail = judge_from_report(args.report)
        if results is None:
            print(tasks_detail)
            sys.exit(2)
        payload_extra = {"tasks": tasks_detail, "report_source": args.report}
    else:
        # 无外部记录：输出演练剧本（PENDING），提示需真实执行
        script = simulate_tasks()
        results = [
            Result("task_drill_4C9", False,
                   "演练未执行（PENDING，需 WinClaw 真实执行 6 个 Agent 任务）",
                   "required", "运行真实任务演练并生成记录 JSON 后重跑 --report", veto=True),
            Result("six_step_gate_4C10", False,
                   "六步法突击测试未执行（需真实任务记录）",
                   "required", "生成含 steps 的任务记录后重跑 --report", veto=True),
        ]
        payload_extra = {"task_scripts": script}

    failed = [r for r in results if not r.passed]
    vetos = [r for r in failed if r.veto]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "task_simulator.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "stage1_tasksim", "overall_status": overall,
        "checks": [r.to_dict() for r in results],
        **payload_extra,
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
        if not args.report:
            print("\n提示：本脚本为演练编排器。6 个 Agent 真实任务演练需由 WinClaw 执行后")
            print("生成 tasks 记录 JSON，再用 --report 判定（对应一票否决 4.C.9/4.C.10）。")

    out_dir = args.out or os.path.join(REPORTS_ROOT, datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "stage1_tasksim.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    log(f"报告已写入: {os.path.join(out_dir, 'stage1_tasksim.json')}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
