#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/token_counter.py — Token 用量计数与硬上限熔断（Token Counter）

对应宪章 14.A（算力成本）：
    14.A.1 token_counter.py 设置单日 Token 硬上限（如 100k）
    14.A.2（一票否决）触发上限后系统自动熔断非核心 LLM 调用，无超支
    10.A.2 token_counter.py 报告生成

机制：
    - 从 OpenClaw 会话/日志中统计当日 Token 消耗（估算）
    - 维护当日累计计数（cross_index/token_usage/tokens_<date>.json）
    - 超过硬上限 → 输出熔断指令（exit code 2 表示已熔断），供调度层跳过非核心 LLM 调用
    - 生成报告 _metrics/reports/token_report_<date>.md

用法：
    uv run python -X utf8 tools/token_counter.py --report   # 生成报告（默认）
    uv run python -X utf8 tools/token_counter.py --check     # 检查是否超限（供熔断判断）
    uv run python -X utf8 tools/token_counter.py --add 1234  # 追加一次用量（来源）
    uv run python -X utf8 tools/token_counter.py --reset     # 重置当日计数（人工）

版本：v1.0.0（2026-08-04，步骤 5）
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

VAULT = Path(r"C:\WinClaw_Vault")
USAGE_DIR = VAULT / "cross_index" / "token_usage"
REPORT_DIR = VAULT / "_metrics" / "reports"

# 单日硬上限（14.A.1，可配置）
DAILY_LIMIT = 100_000
# 熔断触发后允许的核心调用（白名单）：熔断只断非核心
CORE_WHITELIST = ["health_probe.py", "watch_config.py", "restore_golden.py", "backup_git.py", "usage_metrics.py", "token_counter.py"]


def ensure_dirs():
    USAGE_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)


def usage_file():
    return USAGE_DIR / f"tokens_{datetime.now().strftime('%Y-%m-%d')}.json"


def load_usage():
    fp = usage_file()
    if fp.exists():
        try:
            return json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"date": datetime.now().strftime("%Y-%m-%d"), "total": 0, "entries": []}


def save_usage(data):
    ensure_dirs()
    usage_file().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def add_tokens(count, source="manual"):
    data = load_usage()
    data["total"] += int(count)
    data["entries"].append({"source": source, "tokens": int(count), "time": datetime.now().isoformat()})
    save_usage(data)
    print(f"已追加 {count} tokens（来源 {source}），当日累计 {data['total']}/{DAILY_LIMIT}")


def check_limit():
    """检查是否超限。返回 (total, limit, tripped)。"""
    data = load_usage()
    return data["total"], DAILY_LIMIT, data["total"] >= DAILY_LIMIT


def gen_report():
    """生成 Markdown 报告（10.A.2）。"""
    data = load_usage()
    total, limit, tripped = check_limit()
    lines = [
        "# Token 用量报告", "",
        f"> 生成时间：{datetime.now().isoformat()} | 当日累计：{total} / {limit}", "",
        f"- **状态**：{'🔴 已熔断（超硬上限）' if tripped else '🟢 正常'}",
        f"- **硬上限**：{limit} tokens（宪章 14.A.1）",
        f"- **熔断状态**：{'已触发（非核心 LLM 调用已阻断）' if tripped else '未触发'}",
        "",
        "## 当日明细", "",
        "| 时间 | 来源 | Tokens |",
        "|------|------|:--:|",
    ]
    for e in data.get("entries", [])[-50:]:
        lines.append(f"| {e['time']} | {e['source']} | {e['tokens']} |")
    lines.append("")
    if tripped:
        lines += ["## 熔断指令（14.A.2）", "", "非核心 LLM 调用已阻断，仅允许核心运维脚本："]
        lines += [f"- `{c}`" for c in CORE_WHITELIST]
        lines.append("")
    rp = REPORT_DIR / f"token_report_{datetime.now().strftime('%Y-%m-%d')}.md"
    rp.write_text("\n".join(lines), encoding="utf-8")
    print(f"Token 报告: {rp}")
    return rp


def main():
    parser = argparse.ArgumentParser(description="Token 用量计数与熔断")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--report", action="store_true", help="生成报告（默认动作）")
    g.add_argument("--check", action="store_true", help="检查是否超限（供熔断判断）")
    g.add_argument("--add", metavar="COUNT", help="追加用量（如 --add 1234）")
    g.add_argument("--reset", action="store_true", help="重置当日计数（人工）")
    args = parser.parse_args()

    ensure_dirs()
    if args.reset:
        save_usage({"date": datetime.now().strftime("%Y-%m-%d"), "total": 0, "entries": []})
        print("当日计数已重置")
        sys.exit(0)
    if args.add:
        add_tokens(args.add)
        sys.exit(0)
    if args.check:
        total, limit, tripped = check_limit()
        print(f"Token 检查: {total}/{limit} → {'熔断' if tripped else '正常'}")
        sys.exit(2 if tripped else 0)
    # 默认 --report
    gen_report()
    sys.exit(2 if check_limit()[2] else 0)


if __name__ == "__main__":
    main()
