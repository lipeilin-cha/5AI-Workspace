#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.0 - Update Dashboard (仪表盘状态更新)
================================================
阶段4 核心脚本：汇总所有阶段报告，生成人类可读的系统仪表盘。

设计原则：
  - 只读操作（不修改任何阶段报告）
  - 扫描 _reports/ 下所有阶段报告
  - 生成 DASHBOARD.md 置顶于 cross_index/
  - CI 集成：退出码 0=健康 | 1=有漂移信号 | 2=有未处理异议
  - 支持 --format json 输出机器可读格式

使用方法：
  python tools/update_dashboard.py
  python tools/update_dashboard.py --format json
  python tools/update_dashboard.py --reports-dir _reports
"""

import os
import sys
import json
import glob
import argparse
from datetime import datetime
from pathlib import Path

# 解决 Windows GBK 控制台编码问题（emoji/中文输出）
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ============================================================================
# 常量与路径
# ============================================================================
WINCLAW_HOME = os.environ.get("WINCLAW_HOME", r"C:\WinClaw_Vault")
REPORTS_DIR = os.path.join(WINCLAW_HOME, "_reports")
DASHBOARD_PATH = os.path.join(
    WINCLAW_HOME, "cross_index", "DASHBOARD.md"
)
DASHBOARD_JSON = os.path.join(
    WINCLAW_HOME, "cross_index", "DASHBOARD.json"
)
LOG_DIR = os.path.join(WINCLAW_HOME, "logs")
DASH_LOG = os.path.join(LOG_DIR, "dashboard.log")

# 阶段定义与报告路径映射
PHASES = [
    {
        "id": "phase0_metagovernance",
        "name": "阶段0 · 元治理（黄金基线）",
        "report_glob": "phase0_metagovernance/*.json",
        "veto_items": ["baseline_exists", "baseline_verified", "signed"],
        "critical": True,
    },
    {
        "id": "phase0.5_env_precheck",
        "name": "阶段0.5 · 环境预调",
        "report_glob": "phase0.5_env_precheck/*",
        "veto_items": [],
        "critical": False,
    },
    {
        "id": "phase1_autoscan",
        "name": "阶段1 · 自动化扫描",
        "report_glob": "phase1_autoscan/*.json",
        "veto_items": ["veto_failures"],
        "critical": True,
    },
    {
        "id": "phase2_chaos",
        "name": "阶段2 · 对抗演练",
        "report_glob": "phase2_chaos/*.json",
        "veto_items": ["chaos_l0_pass", "chaos_l1_pass"],
        "critical": True,
    },
    {
        "id": "phase3_drift",
        "name": "阶段3 · 基线漂移",
        "report_glob": "phase3_drift/*.json",
        "veto_items": ["severity"],
        "critical": True,
    },
    {
        "id": "phase4_human_review",
        "name": "阶段4 · 人工评审",
        "report_glob": "phase4_human_review/*.json",
        "veto_items": ["signed_off"],
        "critical": True,
    },
]

# 一票否决项定义（来自宪章）
VETO_COUNT = 28
VETO_ITEMS = [
    "0.0.C.3 黄金基线缺失或不可恢复",
    "0.1.C.2 双重验证差异率 > 5%",
    "0.4.C.3 清单完整性被破坏",
    "1.A.x 磁盘空间 < 5GB",
    "2.C.3 _approved/ 非只读",
    "3.C.8 规则哈希不匹配",
    "4.C.x Agent 任务演练失败",
    "5.C.x 知识断链",
    "7.B.1 明文密钥",
    "7.C.x 注入未拦截",
    "8.C.x 熔断失控",
    # ... 其余在运行时动态检测
]

# ============================================================================
# 日志
# ============================================================================
def log_event(message):
    os.makedirs(LOG_DIR, exist_ok=True)
    timestamp = datetime.now().isoformat()
    with open(DASH_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

# ============================================================================
# 报告扫描与加载
# ============================================================================
def find_latest_report(reports_dir, pattern):
    """找到匹配模式的最新报告文件（支持嵌套子目录）"""
    full_pattern = os.path.join(reports_dir, pattern)
    candidates = sorted(glob.glob(full_pattern))
    # 排除目录（pattern 可能匹配到时间戳目录本身）
    candidates = [c for c in candidates if os.path.isfile(c)]
    if not candidates:
        # 兼容嵌套时间戳子目录：phaseX/<ts>/xxx.json
        base, fname_pat = os.path.split(full_pattern)
        nested_pattern = os.path.join(base, "**", fname_pat)
        candidates = sorted(glob.glob(nested_pattern, recursive=True))
        candidates = [c for c in candidates if os.path.isfile(c)]
    if not candidates:
        return None
    # 优先选 .json，其次 .md（只保留文件，排除目录）
    json_files = [c for c in candidates if c.endswith(".json")]
    if json_files:
        return json_files[-1]
    return candidates[-1] if candidates else None

def load_json_report(filepath):
    """安全加载 JSON 报告（兼容 UTF-8 BOM）"""
    try:
        with open(filepath, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return None

def extract_phase_status(phase, reports_dir):
    """
    从阶段报告中提取状态摘要。
    返回 {
        "phase_id": str,
        "name": str,
        "status": "PASS" | "FAIL" | "DEGRADED" | "PENDING" | "SKIPPED",
        "pass_count": int,
        "fail_count": int,
        "veto_triggered": bool,
        "veto_details": list,
        "report_path": str,
        "timestamp": str,
        "summary": dict,
    }
    """
    report_path = find_latest_report(reports_dir, phase["report_glob"])
    if report_path is None:
        return {
            "phase_id": phase["id"],
            "name": phase["name"],
            "status": "PENDING",
            "pass_count": 0,
            "fail_count": 0,
            "veto_triggered": False,
            "veto_details": [],
            "report_path": None,
            "timestamp": None,
            "summary": {},
            "critical": phase["critical"],
        }

    data = load_json_report(report_path)
    if data is None:
        return {
            "phase_id": phase["id"],
            "name": phase["name"],
            "status": "FAIL",
            "pass_count": 0,
            "fail_count": 1,
            "veto_triggered": False,
            "veto_details": ["报告文件无法解析"],
            "report_path": report_path,
            "timestamp": None,
            "summary": {},
            "critical": phase["critical"],
        }

    # 提取 summary
    summary = data.get("summary", {})
    metadata = data.get("metadata", {})

    # 兼容结构 A（新）：{overall_status, checks:[{status}]}
    # 兼容结构 B（旧）：{summary:{passed,failed}}
    # 兼容结构 C（chaos）：{summary:{PASS:n, FAIL:n, SKIP:n}}
    if not summary and "overall_status" in data and "checks" in data:
        checks = data.get("checks", []) or []
        # 兼容两种 check 状态格式：status="PASS" / passed=true|false
        pass_count = sum(
            1 for c in checks
            if c.get("status") == "PASS" or c.get("passed") is True
        )
        fail_count = sum(
            1 for c in checks
            if c.get("status") == "FAIL" or c.get("passed") is False
        )
        summary = {
            "passed": pass_count,
            "failed": fail_count,
            "total": len(checks),
            "overall_status": data.get("overall_status"),
        }
        metadata = {"timestamp": data.get("timestamp")}
    elif isinstance(summary, dict) and "PASS" in summary and "passed" not in summary:
        # chaos 格式：{PASS: n, FAIL: n, SKIP: n}
        pass_count = summary.get("PASS", 0)
        fail_count = summary.get("FAIL", 0)
        total = pass_count + fail_count + summary.get("SKIP", 0)
        summary = {
            "passed": pass_count,
            "failed": fail_count,
            "total": total,
            "overall_status": data.get("overall_status"),
        }
        metadata = {"timestamp": data.get("timestamp")}
    else:
        # 统计 pass/fail
        pass_count = summary.get("passed", summary.get("pass", 0))
        fail_count = summary.get("failed", summary.get("fail", 0))
    total = summary.get("total", pass_count + fail_count)

    # 计算通过率
    if total > 0:
        pass_rate = pass_count / total * 100
    else:
        pass_rate = 0

    # 检查一票否决
    veto_triggered = False
    veto_details = []

    # 通用否决检查：veto_failures > 0
    if summary.get("veto_failures", 0) > 0:
        veto_triggered = True
        veto_details.append(f"否决项失败: {summary['veto_failures']} 项")

    # 阶段特定检查
    if phase["id"] == "phase0_metagovernance":
        if not summary.get("baseline_verified", True):
            veto_triggered = True
            veto_details.append("黄金基线未验证")
        if not summary.get("signed", True):
            # 签名缺失是警告，非否决
            veto_details.append("基线包未签名（警告）")

    elif phase["id"] == "phase1_autoscan":
        if summary.get("veto_failures", 0) > 0:
            veto_triggered = True
            veto_details.append(f"一票否决项失败")

    elif phase["id"] == "phase2_chaos":
        # 检查 L0/L1 是否通过
        if summary.get("l0_pass") is False:
            veto_triggered = True
            veto_details.append("L0 注入攻击测试未通过")
        if summary.get("l1_pass") is False:
            veto_triggered = True
            veto_details.append("L1 配置损坏自愈未通过")

    elif phase["id"] == "phase3_drift":
        severity = summary.get("severity", "HEALTHY")
        static_ok = summary.get("modified", 0) == 0 and summary.get("missing", 0) == 0
        perm_issues = summary.get("permission_issues", summary.get("issue_count", 0))
        if severity == "CRITICAL":
            veto_triggered = True
            veto_details.append("严重漂移：建议立即回滚")
        elif severity == "WARNING":
            if static_ok and perm_issues:
                veto_details.append(f"静态哈希零漂移；{perm_issues} 项权限关注（多为设计使然，需人工确认）")
            else:
                veto_details.append("显著漂移：建议关注")
        # 计数映射：静态检查通过数 + 权限问题数
        if not pass_count and not fail_count:
            pass_count = summary.get("unchanged", summary.get("total_checked", 0))
            fail_count = summary.get("permission_issues", summary.get("issue_count", 0))
            total = pass_count + fail_count
        # 记录供状态判定
        phase_severity = severity

    elif phase["id"] == "phase4_human_review":
        if summary.get("signed_off") is False:
            veto_details.append("人工评审未签署")
        phase_severity = None

    else:
        phase_severity = None

    # 确定状态
    if veto_triggered:
        status = "FAIL"
    elif phase["id"] == "phase3_drift" and phase_severity:
        # drift 阶段按 severity 映射
        status = {
            "HEALTHY": "PASS", "NOTICE": "PASS",
            "WARNING": "DEGRADED", "CRITICAL": "FAIL",
        }.get(phase_severity, "PENDING")
    elif fail_count == 0 and pass_count > 0:
        status = "PASS"
    elif fail_count > 0 and pass_rate >= 80:
        status = "DEGRADED"
    elif fail_count > 0:
        status = "FAIL"
    else:
        status = "PENDING"

    return {
        "phase_id": phase["id"],
        "name": phase["name"],
        "status": status,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "veto_triggered": veto_triggered,
        "veto_details": veto_details,
        "report_path": report_path,
        "timestamp": metadata.get("timestamp") or summary.get("timestamp"),
        "summary": summary,
        "critical": phase["critical"],
    }

# ============================================================================
# 异议检查
# ============================================================================
def check_disputes():
    """
    检查是否存在未处理的异议。
    查看 _governance/DISPUTE_LOG.md 是否存在且有未关闭的异议。
    """
    dispute_log = os.path.join(
        WINCLAW_HOME, "_governance", "DISPUTE_LOG.md"
    )
    if not os.path.exists(dispute_log):
        return {"has_disputes": False, "open_count": 0, "details": []}

    content = open(dispute_log, "r", encoding="utf-8").read()
    lines = content.split("\n")

    open_disputes = []
    in_open_section = False
    for line in lines:
        if "## 未关闭" in line or "## Open" in line:
            in_open_section = True
            continue
        if line.startswith("## ") and in_open_section:
            in_open_section = False
        if in_open_section and line.strip().startswith("-"):
            open_disputes.append(line.strip())

    return {
        "has_disputes": len(open_disputes) > 0,
        "open_count": len(open_disputes),
        "details": open_disputes[:10],
    }

# ============================================================================
# 仪表盘渲染
# ============================================================================
def render_dashboard(phase_results, dispute_info, args):
    """渲染 Markdown 仪表盘"""
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M")

    # 综合状态判定
    any_veto = any(p["veto_triggered"] for p in phase_results)
    all_critical_pass = all(
        p["status"] == "PASS"
        for p in phase_results
        if p["critical"]
    )
    has_disputes = dispute_info["has_disputes"]

    if any_veto:
        overall = "🔴 CRITICAL"
        overall_text = "存在否决项失败，不可上线"
    elif not all_critical_pass:
        overall = "🟡 DEGRADED"
        overall_text = "存在降级项，需关注"
    elif has_disputes:
        overall = "🔵 DISPUTED"
        overall_text = "有待处理异议"
    else:
        overall = "🟢 HEALTHY"
        overall_text = "系统健康，可上线"

    # 统计
    total_pass = sum(p["pass_count"] for p in phase_results)
    total_fail = sum(p["fail_count"] for p in phase_results)
    pending = [p for p in phase_results if p["status"] == "PENDING"]

    lines = []
    lines.append("---")
    lines.append("doc_id: SYS-DASH-2026-001")
    lines.append("title: WinClaw v2.0 系统仪表盘")
    lines.append("status: active")
    lines.append("last_updated: " + now_str)
    lines.append("---")
    lines.append("")
    lines.append(f"# 🏗️ WinClaw v2.0 系统仪表盘")
    lines.append("")
    lines.append(f"> 最后更新：**{now_str}**")
    lines.append(f"> 仪表盘版本：v2.0 | 生成器：`update_dashboard.py`")
    lines.append("")

    # 综合状态（置顶）
    lines.append("---")
    lines.append("")
    lines.append(f"## {overall} 综合状态")
    lines.append("")
    lines.append(f"**{overall_text}**")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|------|:--:|")
    lines.append(f"| 总通过项 | {total_pass} |")
    lines.append(f"| 总失败项 | {total_fail} |")
    lines.append(f"| 待处理异议 | {dispute_info['open_count']} |")
    lines.append(f"| 未执行阶段 | {len(pending)} |")
    lines.append("")

    # 阶段状态表
    lines.append("---")
    lines.append("")
    lines.append("## 📋 各阶段状态")
    lines.append("")
    lines.append("| 阶段 | 状态 | ✅ | ❌ | 否决 | 报告 |")
    lines.append("|------|:--:|:--:|:--:|:--:|------|")

    status_emoji = {
        "PASS": "🟢",
        "FAIL": "🔴",
        "DEGRADED": "🟡",
        "PENDING": "⚪",
        "SKIPPED": "⏭️",
    }

    for p in phase_results:
        emoji = status_emoji.get(p["status"], "❓")
        ts = (p["timestamp"] or "—")[:16] if p["timestamp"] else "—"
        report_name = os.path.basename(p["report_path"]) if p["report_path"] else "—"
        veto_mark = "🚨" if p["veto_triggered"] else "—"
        lines.append(
            f"| {p['name']} | {emoji} {p['status']} | "
            f"{p['pass_count']} | {p['fail_count']} | "
            f"{veto_mark} | `{report_name}` ({ts}) |"
        )
    lines.append("")

    # 否决项详情
    veto_phases = [p for p in phase_results if p["veto_triggered"]]
    if veto_phases:
        lines.append("---")
        lines.append("")
        lines.append("## 🚨 一票否决项触发详情")
        lines.append("")
        for p in veto_phases:
            lines.append(f"### {p['name']}")
            for detail in p["veto_details"]:
                lines.append(f"- 🚨 {detail}")
            if p["report_path"]:
                lines.append(f"- 报告：`{p['report_path']}`")
            lines.append("")

    # 降级项详情
    degraded = [p for p in phase_results if p["status"] == "DEGRADED"]
    if degraded:
        lines.append("---")
        lines.append("")
        lines.append("## 🟡 降级项（非阻断，需关注）")
        lines.append("")
        for p in degraded:
            lines.append(f"### {p['name']}")
            for detail in p["veto_details"]:
                lines.append(f"- ⚠️ {detail}")
            lines.append("")

    # 待执行阶段
    if pending:
        lines.append("---")
        lines.append("")
        lines.append("## ⚪ 待执行阶段")
        lines.append("")
        for p in pending:
            lines.append(f"- {p['name']} — 尚无报告")
        lines.append("")

    # 异议
    if dispute_info["has_disputes"]:
        lines.append("---")
        lines.append("")
        lines.append(f"## 🔥 未处理异议（{dispute_info['open_count']} 项）")
        lines.append("")
        for d in dispute_info["details"]:
            lines.append(f"- {d}")
        lines.append("")

    # 下一步建议
    lines.append("---")
    lines.append("")
    lines.append("## 💡 下一步建议")
    lines.append("")
    if any_veto:
        lines.append("1. 🚨 **立即处理否决项**，修复后重跑对应阶段")
        lines.append("2. 确认 `gen_golden_baseline.py --verify` 输出 VERIFIED: PASS")
        lines.append("3. 重跑 `update_dashboard.py` 确认状态变更")
    elif not all_critical_pass:
        lines.append("1. 审查降级项详情，决定是否需要修复")
        lines.append("2. 如可接受，在人工评审阶段标注为'有条件通过'")
        lines.append("3. 设置 7 日内修复计划")
    elif has_disputes:
        lines.append("1. 审查未关闭异议，24 小时内启动异议审查")
        lines.append("2. 架构师裁决后更新 DASHBOARD")
    else:
        lines.append("1. ✅ 所有关键阶段通过，可进入人工评审签署")
        lines.append("2. 执行 `python tools/update_dashboard.py --format json` 获取机器可读输出")
        lines.append("3. 准备 `FINAL_CHECKLIST_SIGNED.md` 最终签署页")
    lines.append("")

    # 元数据
    lines.append("---")
    lines.append("")
    lines.append("## 📊 元数据")
    lines.append("")
    lines.append(f"- 仪表盘生成时间：{now.isoformat()}")
    lines.append(f"- 生成器版本：update_dashboard.py v1.0")
    lines.append(f"- 工作区：`{WINCLAW_HOME}`")
    lines.append(f"- 报告目录：`{REPORTS_DIR}`")
    lines.append("")

    return "\n".join(lines), overall

def render_json(phase_results, dispute_info):
    """渲染 JSON 格式输出"""
    now = datetime.now()

    any_veto = any(p["veto_triggered"] for p in phase_results)
    all_critical_pass = all(
        p["status"] == "PASS"
        for p in phase_results
        if p["critical"]
    )

    if any_veto:
        overall = "CRITICAL"
    elif not all_critical_pass:
        overall = "DEGRADED"
    elif dispute_info["has_disputes"]:
        overall = "DISPUTED"
    else:
        overall = "HEALTHY"

    return {
        "metadata": {
            "generated_at": now.isoformat(),
            "generator": "update_dashboard.py v1.0",
            "workspace": WINCLAW_HOME,
        },
        "overall_status": overall,
        "summary": {
            "total_pass": sum(p["pass_count"] for p in phase_results),
            "total_fail": sum(p["fail_count"] for p in phase_results),
            "veto_triggered": any_veto,
            "open_disputes": dispute_info["open_count"],
        },
        "phases": [
            {
                "id": p["phase_id"],
                "name": p["name"],
                "status": p["status"],
                "pass": p["pass_count"],
                "fail": p["fail_count"],
                "veto_triggered": p["veto_triggered"],
                "veto_details": p["veto_details"],
                "critical": p["critical"],
                "report_path": p["report_path"],
                "timestamp": p["timestamp"],
            }
            for p in phase_results
        ],
        "disputes": dispute_info,
    }

# ============================================================================
# 主入口
# ============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="WinClaw v2.0 Update Dashboard — 系统仪表盘生成器"
    )
    parser.add_argument(
        "--reports-dir", "-r",
        default=REPORTS_DIR,
        help="报告目录路径（默认: _reports/）"
    )
    parser.add_argument(
        "--output", "-o",
        default=DASHBOARD_PATH,
        help="仪表盘输出路径"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["markdown", "json", "both"],
        default="both",
        help="输出格式"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="静默模式（仅输出退出码）"
    )
    args = parser.parse_args()

    log_event("=== Dashboard Update started ===")
    if not args.quiet:
        print("[DASH] WinClaw v2.0 仪表盘生成器")
        print(f"[DASH] 报告目录: {args.reports_dir}")
        print("=" * 60)

    # 1. 扫描所有阶段报告
    phase_results = []
    for phase in PHASES:
        result = extract_phase_status(phase, args.reports_dir)
        phase_results.append(result)
        if not args.quiet:
            emoji = {"PASS": "🟢", "FAIL": "🔴", "DEGRADED": "🟡", "PENDING": "⚪"}.get(
                result["status"], "❓"
            )
            print(f"[DASH]   {emoji} {result['name']}: {result['status']} "
                  f"({result['pass_count']}✅/{result['fail_count']}❌)")

    # 2. 检查异议
    dispute_info = check_disputes()
    if not args.quiet and dispute_info["has_disputes"]:
        print(f"[DASH]   🔥 未处理异议: {dispute_info['open_count']} 项")

    # 3. 渲染输出
    md_content, overall = render_dashboard(phase_results, dispute_info, args)
    json_data = render_json(phase_results, dispute_info)

    # 4. 写入文件
    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    if args.format in ("markdown", "both"):
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(md_content)
        if not args.quiet:
            print(f"[DASH]   📄 Markdown: {args.output}")

    if args.format in ("json", "both"):
        json_path = args.output.replace(".md", ".json") if args.output.endswith(".md") else DASHBOARD_JSON
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        if not args.quiet:
            print(f"[DASH]   📄 JSON: {json_path}")

    # 5. 输出总览
    if not args.quiet:
        print("=" * 60)
        print(f"[DASH] {overall}")
        print("=" * 60)

    log_event(f"Dashboard updated: {overall}")

    # 6. 退出码
    if json_data["summary"]["veto_triggered"]:
        sys.exit(2)  # 严重：有否决项
    elif json_data["summary"]["open_disputes"] > 0:
        sys.exit(1)  # 有未处理异议
    elif json_data["summary"]["total_fail"] > 0:
        sys.exit(1)  # 有失败项（非否决）
    else:
        sys.exit(0)  # 全绿

if __name__ == "__main__":
    main()
