#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.0 - Drift Analyzer v3.0 (综合增强版)
===============================================
融合双方优势：
  - 三级检测：静态哈希 / 权限漂移(icacls) / 动态金丝雀
  - 自动回滚 (--auto-rollback)
  - 退出码 0=健康 | 1=漂移(可容忍) | 2=严重(建议回滚)
  - 多格式基线包解析 (.pkg / .md / .json)
  - Windows 11 Pro 深度适配

使用方法：
  python tools/drift_analyzer.py
  python tools/drift_analyzer.py --baseline _governance/03_暂未使用/verification/baselines/golden_baseline_20260803_085130.pkg
  python tools/drift_analyzer.py --auto-rollback --threshold 15
"""

import os
import sys
import json
import re
import hashlib
import subprocess
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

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
DEFAULT_BASELINE = os.path.join(
    WINCLAW_HOME,
    "_governance", "verification", "baselines",
    "golden_baseline_20260803_085130.pkg"
)


def latest_baseline():
    """自动选择最新基线包（baselines 目录按名称排序取最新 .pkg）。"""
    base_dir = os.path.join(WINCLAW_HOME, "_governance", "verification", "baselines")
    try:
        pkgs = sorted([f for f in os.listdir(base_dir)
                       if f.startswith("golden_baseline_") and f.endswith(".pkg")])
        if pkgs:
            return os.path.join(base_dir, pkgs[-1])
    except OSError:
        pass
    return DEFAULT_BASELINE
REPORTS_DIR = os.path.join(WINCLAW_HOME, "_reports", "phase3_drift")
LOG_DIR = os.path.join(WINCLAW_HOME, "logs")
DRIFT_LOG = os.path.join(LOG_DIR, "drift_analyzer.log")

# 需要检测权限的关键目录（宪章 2.C.3 只读要求）
PROTECTED_DIRS = [
    os.path.join(WINCLAW_HOME, "_approved"),
    os.path.join(WINCLAW_HOME, "_governance"),
    os.path.join(WINCLAW_HOME, "_archive"),
]

# 严重漂移判定阈值
DRIFT_THRESHOLD_PCT = 15.0  # Δ 超过此值触发告警

# 排除扫描的路径
EXCLUSIONS = [
    "_staging", "_archive", "_logs", "logs",
    "node_modules", ".git", "__pycache__",
    ".pytest_cache", "*.pyc", "*.bak", "*.backup",
    "backup_auto_fix", "cross_index/loop_guard_state.json",
    ".venv", "venv", "env",
]

# ============================================================================
# 日志
# ============================================================================
def log_event(message: str) -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    timestamp = datetime.now().isoformat()
    with open(DRIFT_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

# ============================================================================
# 工具函数
# ============================================================================
def calculate_sha256(file_path: str, chunk_size: int = 4096) -> Optional[str]:
    """计算文件 SHA256，失败返回 None"""
    sha256 = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except (FileNotFoundError, PermissionError, IsADirectoryError):
        return None

def is_excluded(rel_path: str) -> bool:
    """检查路径是否应被排除"""
    rel = rel_path.replace("\\", "/")
    parts = rel.split("/")
    for ex in EXCLUSIONS:
        if "/" in ex and "*" not in ex:
            # 完整相对路径精确匹配（如 cross_index/loop_guard_state.json）
            if ex == rel:
                return True
            continue
        if "*" in ex:
            # 通配符模式：匹配任意路径段
            pat = ex.replace("*", "")
            if any(pat in p for p in parts):
                return True
        elif ex in parts:
            # 精确匹配路径段（目录/文件名）——避免 env 误伤 tools/env_precheck.py
            return True
    return False

# ============================================================================
# 基线包加载（增强版：支持 .pkg / .md / .json）
# ============================================================================
def load_baseline(baseline_path: str) -> Optional[Dict[str, Any]]:
    """加载基线包，支持多种格式"""
    path = Path(baseline_path)
    if not path.exists():
        log_event(f"ERROR: Baseline not found: {baseline_path}")
        return None

    content = path.read_text(encoding="utf-8")
    data = None

    # 尝试1：纯 JSON
    if content.lstrip().startswith("{"):
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            pass

    # 尝试2：从 Markdown 代码块中提取 JSON
    if data is None:
        match = re.search(r"```(?:json)?\s*(.*?)\s*```", content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

    # 尝试3：宽松解析（查找第一个 { 到最后一个 }）
    if data is None:
        try:
            start = content.find("{")
            end = content.rfind("}")
            if start != -1 and end != -1:
                data = json.loads(content[start:end+1])
        except json.JSONDecodeError:
            pass

    if data is None:
        log_event(f"ERROR: Cannot parse baseline: {baseline_path}")
        return None

    # 统一格式：提取 files 字典
    if "files" in data:
        return data
    elif isinstance(data, dict) and any(isinstance(v, str) and len(v) == 64 for v in data.values()):
        # 如果整个 dict 就是 hash 映射
        return {"files": data}
    return {"files": data.get("files", {})}

# ============================================================================
# 文件扫描
# ============================================================================
def scan_current_files(root_dir: str, baseline_files: Dict[str, str]) -> Dict[str, str]:
    """扫描当前文件系统，返回 {相对路径: sha256}"""
    results = {}
    root = Path(root_dir)

    # 确定扫描范围：基线中的目录 + 关键目录
    scan_dirs = set()
    for fpath in baseline_files.keys():
        full = Path(root_dir) / fpath
        if full.parent.exists():
            scan_dirs.add(str(full.parent))

    # 关键目录
    extra_dirs = [
        os.path.join(root_dir, "tools"),
        os.path.join(root_dir, "_governance"),
        os.path.join(root_dir, "_approved"),
        os.path.join(root_dir, "01_winclaw_core"),
        os.path.join(root_dir, "01_winclaw_core", "agents"),
    ]
    for d in extra_dirs:
        if os.path.isdir(d):
            scan_dirs.add(d)

    for scan_dir in scan_dirs:
        if not os.path.isdir(scan_dir):
            continue
        for dirpath, dirnames, filenames in os.walk(scan_dir):
            rel_dir = os.path.relpath(dirpath, root_dir).replace("\\", "/")
            if is_excluded(rel_dir):
                dirnames.clear()
                continue
            for fname in filenames:
                fpath = os.path.join(dirpath, fname)
                rel_path = os.path.relpath(fpath, root_dir).replace("\\", "/")
                if is_excluded(rel_path):
                    continue
                h = calculate_sha256(fpath)
                if h:
                    results[rel_path] = h

    return results

# ============================================================================
# 第一级：静态哈希对比
# ============================================================================
def detect_static_drift(baseline_files: Dict[str, str],
                        current_files: Dict[str, str]) -> Dict[str, Any]:
    """对比基线 vs 当前，返回缺失/修改/新增/未变更"""
    baseline_keys = set(baseline_files.keys())
    current_keys = set(current_files.keys())

    missing = sorted(baseline_keys - current_keys)
    extra = sorted(current_keys - baseline_keys)
    common = sorted(baseline_keys & current_keys)

    modified = []
    unchanged = []
    for key in common:
        if baseline_files[key] != current_files[key]:
            modified.append({
                "path": key,
                "baseline_hash": baseline_files[key][:16] + "...",
                "current_hash": current_files[key][:16] + "...",
            })
        else:
            unchanged.append(key)

    return {
        "missing": missing,
        "modified": modified,
        "extra": extra,
        "unchanged_count": len(unchanged),
    }

# ============================================================================
# 第二级：权限漂移检测（来自你的版本，适配 Win11 Pro）
# ============================================================================
def detect_permission_drift() -> List[Dict[str, Any]]:
    """检查关键目录是否仍为只读（调用 icacls）"""
    results = []

    for dpath in PROTECTED_DIRS:
        if not os.path.isdir(dpath):
            results.append({
                "path": dpath,
                "exists": False,
                "readonly": None,
                "details": "目录不存在",
                "pass": False,
            })
            continue

        readonly = True
        details = ""

        try:
            if os.name == "nt":
                # Windows: 调用 icacls
                r = subprocess.run(
                    ["icacls", dpath],
                    capture_output=True, text=True, timeout=10,
                    shell=True
                )
                output = r.stdout.strip()

                # 检测是否存在 (F) 完全控制 或 (W) 写入 权限
                lines = output.split("\n")
                for line in lines:
                    line = line.strip()
                    if not line or line.startswith(dpath):
                        continue

                    # 跳过标准系统条目
                    if "NT AUTHORITY" in line or "BUILTIN" in line:
                        continue
                    if "SYSTEM" in line or "Administrators" in line:
                        # Administrators 可以有写权限（管理员进程），但我们要检测的是"非管理员用户"的写权限
                        continue
                    if "CREATOR OWNER" in line or "CREATOR" in line:
                        # CREATOR OWNER 是 Windows 继承机制内建条目（未来创建者），非实际用户，不构成写权限
                        continue

                    # 检查是否有 (F) 或 (W)
                    if "(F)" in line and "deny" not in line.lower():
                        readonly = False
                        details = f"完全控制权限: {line[:80]}"
                        break
                    if "(W)" in line and "deny" not in line.lower():
                        readonly = False
                        details = f"写入权限: {line[:80]}"
                        break

                if readonly:
                    details = "只读 (RX) 确认"
            else:
                # Linux/Mac: 检查组/其他写权限
                import stat
                st = os.stat(dpath)
                if st.st_mode & (stat.S_IWOTH | stat.S_IWGRP):
                    readonly = False
                    details = f"权限 {oct(st.st_mode)} 允许组/其他写入"
                else:
                    details = f"权限 {oct(st.st_mode)} 确认只读"
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            details = f"无法检查: {e}"
            readonly = None

        # _approved 必须只读，_governance 也建议只读
        is_critical = "_approved" in dpath
        is_pass = readonly is True
        if is_critical and not is_pass:
            is_pass = False

        results.append({
            "path": dpath,
            "exists": True,
            "readonly": readonly,
            "details": details,
            "pass": is_pass,
            "critical": is_critical,
        })

    return results

# ============================================================================
# 第三级：动态金丝雀检测（智能降级）
# ============================================================================
def detect_canary_drift(baseline_data: Dict[str, Any]) -> Dict[str, Any]:
    """运行金丝雀测试，智能获取基线评分"""
    details = []
    baseline_score = 95.0  # 默认值

    # 尝试从基线包元数据中获取金丝雀评分
    if "meta" in baseline_data and "canary_score" in baseline_data["meta"]:
        baseline_score = float(baseline_data["meta"]["canary_score"])
        details.append(f"从基线包提取金丝雀基线: {baseline_score}%")
    else:
        details.append(f"基线包无金丝雀评分，使用默认值: {baseline_score}%")

    # 尝试调用 canary_scorer.py 获取当前评分
    current_score = baseline_score
    canary_script = os.path.join(WINCLAW_HOME, "tools", "canary_scorer.py")
    if os.path.exists(canary_script):
        try:
            r = subprocess.run(
                [sys.executable, canary_script, "--score-only"],
                capture_output=True, text=True, timeout=30,
                cwd=WINCLAW_HOME,
            )
            if r.returncode == 0:
                # 尝试多种格式解析
                output = r.stdout.strip()
                match = re.search(r"score[:\s]+([\d.]+)", output, re.IGNORECASE)
                if match:
                    current_score = float(match.group(1))
                    details.append(f"canary_scorer 返回: {current_score}%")
                else:
                    # 尝试直接数字
                    num_match = re.search(r"([\d.]+)", output)
                    if num_match and float(num_match.group(1)) <= 100:
                        current_score = float(num_match.group(1))
                        details.append(f"canary_scorer 返回(纯数字): {current_score}%")
                    else:
                        details.append(f"canary_scorer 输出无法解析: {output[:100]}")
            else:
                details.append(f"canary_scorer 执行失败 (rc={r.returncode})，使用默认评分")
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            details.append(f"canary_scorer 调用异常: {e}")
    else:
        details.append("canary_scorer.py 不存在，使用默认评分")

    delta = baseline_score - current_score
    delta_pct = abs(delta) / baseline_score * 100 if baseline_score > 0 else 0

    return {
        "baseline_score": round(baseline_score, 2),
        "current_score": round(current_score, 2),
        "delta": round(delta, 2),
        "delta_pct": round(delta_pct, 2),
        "alert": delta_pct > DRIFT_THRESHOLD_PCT,
        "details": details,
    }

# ============================================================================
# 报告生成
# ============================================================================
def generate_report(baseline_data: Dict[str, Any],
                    static: Dict[str, Any],
                    permissions: List[Dict[str, Any]],
                    canary: Dict[str, Any],
                    args: argparse.Namespace) -> Tuple[Dict[str, Any], str]:
    """生成完整漂移报告，附带严重度判定"""
    timestamp = datetime.now()
    ts_str = timestamp.strftime("%Y%m%d_%H%M%S")

    issues = []

    # 1. 静态漂移 -> 问题列表
    for m in static["missing"]:
        is_critical = any(c in m for c in ["SOUL.md", "AGENTS.md", "Constitution.md", "openclaw.json"])
        issues.append({
            "severity": "CRITICAL" if is_critical else "HIGH",
            "type": "MISSING",
            "path": m,
            "details": "文件缺失"
        })

    for m in static["modified"]:
        is_config = "openclaw.json" in m["path"] or "config" in m["path"].lower()
        issues.append({
            "severity": "CRITICAL" if is_config else "MEDIUM",
            "type": "MODIFIED",
            "path": m["path"],
            "details": f"哈希变更: {m['baseline_hash']} -> {m['current_hash']}"
        })

    # 2. 权限漂移 -> 问题列表
    for p in permissions:
        if not p["pass"]:
            sev = "CRITICAL" if p.get("critical", False) else "HIGH"
            issues.append({
                "severity": sev,
                "type": "PERMISSION_DRIFT",
                "path": p["path"],
                "details": p["details"]
            })

    # 3. 金丝雀漂移 -> 问题列表
    if canary["alert"]:
        issues.append({
            "severity": "HIGH",
            "type": "CANARY_DRIFT",
            "path": "system_behavior",
            "details": f"Δ={canary['delta_pct']:.1f}%, 阈值={DRIFT_THRESHOLD_PCT}%"
        })

    # 综合严重度
    if any(i["severity"] == "CRITICAL" for i in issues):
        severity = "CRITICAL"
    elif any(i["severity"] == "HIGH" for i in issues):
        severity = "WARNING"
    elif issues:
        severity = "NOTICE"
    else:
        severity = "HEALTHY"

    report = {
        "metadata": {
            "phase": "phase3_drift_detection",
            "timestamp": timestamp.isoformat(),
            "checklist_version": "v3.0",
            "executor": "WinClaw-drift-analyzer/3.0",
            "baseline_ref": args.baseline,
            "severity": severity,
        },
        "summary": {
            "total_checked": static["unchanged_count"] + len(static["missing"]) + len(static["modified"]),
            "unchanged": static["unchanged_count"],
            "missing": len(static["missing"]),
            "modified": len(static["modified"]),
            "extra": len(static["extra"]),
            "permission_issues": sum(1 for p in permissions if not p["pass"]),
            "canary_delta_pct": canary["delta_pct"],
            "canary_alert": canary["alert"],
            "severity": severity,
            "issue_count": len(issues),
        },
        "static_drift": static,
        "permission_drift": permissions,
        "canary_drift": canary,
        "issues": issues,
    }

    return report, ts_str

# ============================================================================
# 写入报告
# ============================================================================
def write_reports(report: Dict[str, Any], ts_str: str, args: argparse.Namespace) -> Tuple[Path, Path]:
    """写入 JSON + Markdown 报告"""
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / f"drift_report_{ts_str}.json"
    md_path = output_dir / f"drift_report_{ts_str}.md"

    # JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Markdown
    severity = report["summary"]["severity"]
    emoji = {"HEALTHY": "🟢", "NOTICE": "🔵", "WARNING": "🟡", "CRITICAL": "🔴"}[severity]

    lines = []
    lines.append("---")
    lines.append("doc_id: SYS-DRIFT-2026-001")
    lines.append("title: WinClaw v2.0 基线漂移检测报告")
    lines.append("status: active")
    lines.append(f"last_updated: {report['metadata']['timestamp']}")
    lines.append("---")
    lines.append("")
    lines.append(f"# {emoji} WinClaw v2.0 基线漂移检测报告 v3.0")
    lines.append("")
    lines.append(f"> 生成时间：{report['metadata']['timestamp']}")
    lines.append(f"> 基线参考：`{report['metadata']['baseline_ref']}`")
    lines.append(f"> 检测器版本：v3.0 (综合增强版)")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 总览
    s = report["summary"]
    lines.append("## 📊 总览")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|------|:--:|")
    lines.append(f"| 综合状态 | **{emoji} {severity}** |")
    lines.append(f"| 已检查文件 | {s['total_checked']} |")
    lines.append(f"| ✅ 未变更 | {s['unchanged']} |")
    lines.append(f"| ❌ 缺失 | {s['missing']} |")
    lines.append(f"| ⚠️ 已修改 | {s['modified']} |")
    lines.append(f"| ➕ 新增(基线外) | {s['extra']} |")
    lines.append(f"| 🔒 权限问题 | {s['permission_issues']} |")
    lines.append(f"| 🐤 金丝雀 Δ | {s['canary_delta_pct']}% |")
    lines.append("")

    # 缺失
    if report["static_drift"]["missing"]:
        lines.append("## ❌ 缺失文件")
        lines.append("")
        for m in report["static_drift"]["missing"][:30]:
            lines.append(f"- `{m}`")
        if len(report["static_drift"]["missing"]) > 30:
            lines.append(f"- ... 还有 {len(report['static_drift']['missing']) - 30} 个")
        lines.append("")

    # 修改
    if report["static_drift"]["modified"]:
        lines.append("## ⚠️ 已修改文件")
        lines.append("")
        lines.append("| 文件 | 基线哈希 | 当前哈希 |")
        lines.append("|------|---------|---------|")
        for m in report["static_drift"]["modified"][:20]:
            lines.append(f"| `{m['path']}` | `{m['baseline_hash']}` | `{m['current_hash']}` |")
        if len(report["static_drift"]["modified"]) > 20:
            lines.append(f"| ... 还有 {len(report['static_drift']['modified']) - 20} 个 | | |")
        lines.append("")

    # 权限
    lines.append("## 🔒 权限漂移")
    lines.append("")
    for p in report["permission_drift"]:
        icon = "✅" if p["pass"] else ("❌" if p.get("critical", False) else "⚠️")
        lines.append(f"- {icon} `{p['path']}` — {p['details']}")
    lines.append("")

    # 金丝雀
    c = report["canary_drift"]
    lines.append("## 🐤 金丝雀评分")
    lines.append("")
    lines.append(f"- 基线评分：{c['baseline_score']}%")
    lines.append(f"- 当前评分：{c['current_score']}%")
    icon = "🚨" if c["alert"] else "✅"
    lines.append(f"- Δ 变化：{icon} {c['delta']}% ({c['delta_pct']:.1f}%)")
    for d in c["details"]:
        lines.append(f"  - {d}")
    lines.append("")

    # 问题清单
    if report["issues"]:
        lines.append("## 🔥 问题清单")
        lines.append("")
        sorted_issues = sorted(report["issues"], key=lambda x: {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}[x["severity"]])
        for i in sorted_issues:
            sev_icon = {"CRITICAL": "🚨", "HIGH": "⚠️", "MEDIUM": "🟡", "LOW": "🔵"}[i["severity"]]
            lines.append(f"- {sev_icon} **[{i['severity']}]** `{i['type']}` — `{i['path']}`")
            if "details" in i:
                lines.append(f"  - {i['details']}")
        lines.append("")

    # 修复建议
    lines.append("## 🔧 修复建议")
    lines.append("")
    if severity == "HEALTHY":
        lines.append("系统状态健康，无漂移问题。建议下次定期扫描。")
    elif severity == "NOTICE":
        lines.append("存在轻微漂移（新增文件为主），建议审查新增内容是否合规。")
    elif severity == "WARNING":
        lines.append("存在显著漂移，建议：")
        lines.append("1. 审查所有 MODIFIED 文件的变更内容")
        lines.append("2. 确认金丝雀评分下降原因")
        lines.append("3. 如确认无恶意，可重新生成基线包")
    elif severity == "CRITICAL":
        lines.append("🚨 **严重漂移！建议立即处理：**")
        lines.append("1. 检查 MISSING 文件是否被误删")
        lines.append("2. 检查 PERMISSION_DRIFT 是否导致安全漏洞")
        lines.append("3. 执行 `python tools/rollback_to_baseline.py --auto` 恢复")
        lines.append("4. 如确认需要更新基线，执行 `python tools/gen_golden_baseline.py`")
    lines.append("")

    md_content = "\n".join(lines)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    return json_path, md_path

# ============================================================================
# 自动回滚（我的版本优势）
# ============================================================================
def attempt_auto_rollback(report: Dict[str, Any]) -> Tuple[bool, str]:
    """当检测到严重漂移时自动回滚"""
    severity = report["summary"]["severity"]
    if severity != "CRITICAL":
        return False, "非严重状态，不需要自动回滚"

    rollback_script = os.path.join(WINCLAW_HOME, "tools", "rollback_to_baseline.py")
    if not os.path.exists(rollback_script):
        return False, f"回滚脚本不存在: {rollback_script}"

    try:
        r = subprocess.run(
            [sys.executable, rollback_script, "--auto"],
            capture_output=True, text=True, timeout=120,
            cwd=WINCLAW_HOME,
        )
        log_event(f"AUTO-ROLLBACK: rc={r.returncode}")
        if r.returncode == 0:
            return True, "回滚成功"
        else:
            return False, f"回滚失败: {r.stderr[:200] if r.stderr else '未知错误'}"
    except Exception as e:
        return False, f"回滚异常: {e}"

# ============================================================================
# 主入口
# ============================================================================
def main():
    global DRIFT_THRESHOLD_PCT
    parser = argparse.ArgumentParser(
        description="WinClaw v2.0 Drift Analyzer v3.0 — 基线漂移检测"
    )
    parser.add_argument(
        "--baseline", "-b",
        default=latest_baseline(),
        help="黄金基线包路径"
    )
    parser.add_argument(
        "--output", "-o",
        default=REPORTS_DIR,
        help="报告输出目录"
    )
    parser.add_argument(
        "--threshold", "-t",
        type=float,
        default=DRIFT_THRESHOLD_PCT,
        help=f"漂移告警阈值 (默认: {DRIFT_THRESHOLD_PCT}%%)"
    )
    parser.add_argument(
        "--auto-rollback",
        action="store_true",
        help="检测到严重漂移时自动回滚"
    )
    parser.add_argument(
        "--skip-canary",
        action="store_true",
        help="跳过金丝雀评分（canary_scorer 为模拟脚本时使用）"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="静默模式"
    )
    args = parser.parse_args()

    # 更新全局阈值
    DRIFT_THRESHOLD_PCT = args.threshold

    log_event("=== Drift Analyzer v3.0 started ===")
    if not args.quiet:
        print("[DRIFT] WinClaw v2.0 基线漂移检测 v3.0 (综合增强版)")
        print(f"[DRIFT] 基线包: {args.baseline}")
        print(f"[DRIFT] 输出目录: {args.output}")
        print(f"[DRIFT] 漂移阈值: {args.threshold}%")
        print("=" * 60)

    # 1. 加载基线
    baseline_data = load_baseline(args.baseline)
    if baseline_data is None:
        print(f"[DRIFT] ❌ 无法加载基线包: {args.baseline}", file=sys.stderr)
        log_event("ERROR: Baseline load failed")
        sys.exit(2)

    baseline_files = baseline_data.get("files", {})
    if not args.quiet:
        print(f"[DRIFT] ✅ 基线加载成功: {len(baseline_files)} 个文件记录")

    # 2. 扫描当前文件
    if not args.quiet:
        print("[DRIFT] 📂 扫描当前文件系统...")
    current_files = scan_current_files(WINCLAW_HOME, baseline_files)
    if not args.quiet:
        print(f"[DRIFT]    当前扫描到: {len(current_files)} 个文件")

    # 3. 三级检测
    if not args.quiet:
        print("[DRIFT] 🔍 执行静态哈希对比...")
    static = detect_static_drift(baseline_files, current_files)

    if not args.quiet:
        print("[DRIFT] 🔒 检查权限漂移...")
    permissions = detect_permission_drift()

    if not args.quiet:
        print("[DRIFT] 🐤 执行金丝雀评分...")
    if args.skip_canary:
        # 跳过金丝雀（canary_scorer 为模拟脚本，无真实模型调用）
        baseline_score = float(baseline_data.get("meta", {}).get("canary_score", 95.0))
        canary = {
            "baseline_score": round(baseline_score, 2),
            "current_score": round(baseline_score, 2),
            "delta": 0.0,
            "delta_pct": 0.0,
            "alert": False,
            "details": ["金丝雀评分已跳过 (--skip-canary)"],
        }
    else:
        canary = detect_canary_drift(baseline_data)

    # 4. 生成报告
    report, ts_str = generate_report(baseline_data, static, permissions, canary, args)
    json_path, md_path = write_reports(report, ts_str, args)

    # 5. 输出结果
    s = report["summary"]
    severity = s["severity"]
    emoji = {"HEALTHY": "🟢", "NOTICE": "🔵", "WARNING": "🟡", "CRITICAL": "🔴"}[severity]

    if not args.quiet:
        print("=" * 60)
        print(f"[DRIFT] {emoji} 综合状态: {severity}")
        print(f"[DRIFT]   未变更: {s['unchanged']} | 缺失: {s['missing']} | 修改: {s['modified']} | 新增: {s['extra']}")
        print(f"[DRIFT]   权限问题: {s['permission_issues']} | 金丝雀 Δ: {s['canary_delta_pct']}%")
        print(f"[DRIFT]")
        print(f"[DRIFT] 📄 JSON: {json_path}")
        print(f"[DRIFT] 📄 Markdown: {md_path}")

    log_event(f"Drift complete: {severity} (issues={s['issue_count']})")

    # 6. 自动回滚（仅当设置且严重）
    if args.auto_rollback and severity == "CRITICAL":
        if not args.quiet:
            print("[DRIFT] 🚨 触发自动回滚...")
        ok, msg = attempt_auto_rollback(report)
        if not args.quiet:
            print(f"[DRIFT]   {'✅' if ok else '❌'} {msg}")
        log_event(f"Auto-rollback: ok={ok}, msg={msg}")

    # 7. 退出码（对齐蓝图）
    # 0 = 健康 | 1 = 警告/漂移 | 2 = 严重/回滚
    exit_code = {"HEALTHY": 0, "NOTICE": 0, "WARNING": 1, "CRITICAL": 2}[severity]
    sys.exit(exit_code)

if __name__ == "__main__":
    main()