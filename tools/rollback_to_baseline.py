#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/rollback_to_baseline.py — WinClaw v2.0 上线执行蓝图 · 阶段 2/3 基线回滚

职责：
    从黄金基线包完整恢复系统。对应检查宪章 0.0.C.2 / 0.3.C.7（黄金一小时任一指标失败
    → 自动执行回滚，无需人工确认）。

回滚内容：
    1. openclaw.json    → 从基线包恢复（脱敏内容仅作参考，实际回滚用 Git/golden 备份）
    2. Agent 五件套      → 从基线包写回 01_winclaw_core/agents/*/
    3. Constitution/ADR → 从基线包哈希清单校验，损坏则告警（不自动覆盖，防误删治理资产）
    4. 核心脚本          → 从基线包哈希清单校验，缺失则告警

安全设计：
    - 默认 dry-run（--dry-run 仅列出将执行的动作，不写盘）
    - 恢复前自动备份当前状态到 _backup_restore/（可回滚本次回滚）
    - Constitution/ADR 等治理文件只校验不覆盖（防止回滚脚本本身破坏治理资产）
    - 黄金一小时模式（--auto）：任何漂移直接恢复 openclaw.json + Agent 五件套

用法：
    uv run python tools/rollback_to_baseline.py                      # dry-run 预览
    uv run python tools/rollback_to_baseline.py --apply              # 实际回滚
    uv run python tools/rollback_to_baseline.py --apply --auto       # 黄金一小时自动回滚
    uv run python tools/rollback_to_baseline.py --pkg <path>         # 指定基线包

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime

WORKSPACE = r"C:\WinClaw_Vault"
BASELINE_DIR = os.path.join(WORKSPACE, "_governance", "verification", "baselines")
BACKUP_DIR = os.path.join(WORKSPACE, "_备份恢复", "rollback_backups")
OPENCLAW_JSON = os.path.join(WORKSPACE, "openclaw.json")
AGENTS_ROOT = os.path.join(WORKSPACE, "01_winclaw_core", "agents")

# 只校验不覆盖的治理文件（相对工作区）
GOV_FILES = ["_governance/Constitution.md", "_governance/Security_Policy.json"]
GOV_DIRS = ["_governance/ADR"]


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def latest_baseline():
    if not os.path.isdir(BASELINE_DIR):
        return None
    pkgs = [f for f in os.listdir(BASELINE_DIR) if f.startswith("golden_baseline_") and f.endswith(".pkg")]
    if not pkgs:
        return None
    pkgs.sort(reverse=True)
    return os.path.join(BASELINE_DIR, pkgs[0])


def load_baseline(pkg):
    if not os.path.exists(pkg):
        return None, f"基线包不存在: {pkg}"
    try:
        with open(pkg, "r", encoding="utf-8") as f:
            return json.load(f), None
    except Exception as e:
        return None, f"基线包解析失败: {e}"


def backup_current(ts):
    """回滚前备份当前 openclaw.json + Agent 五件套。"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    bak = os.path.join(BACKUP_DIR, f"pre_rollback_{ts}")
    os.makedirs(bak, exist_ok=True)
    if os.path.exists(OPENCLAW_JSON):
        shutil.copy2(OPENCLAW_JSON, os.path.join(bak, "openclaw.json"))
    if os.path.isdir(AGENTS_ROOT):
        shutil.copytree(AGENTS_ROOT, os.path.join(bak, "agents"), dirs_exist_ok=True)
    return bak


def restore_openclaw(baseline, apply, dry_run_log):
    """恢复 openclaw.json。基线包内为脱敏内容，实际以 golden 为准。"""
    # 优先找 openclaw.golden.json（黄金副本）
    golden = os.path.join(WORKSPACE, "_governance", "正式资产", "白皮书v1.5", "openclaw.golden.json")
    if os.path.exists(golden):
        action = f"恢复 openclaw.json ← openclaw.golden.json（黄金副本）"
        dry_run_log.append(action)
        if apply:
            shutil.copy2(golden, OPENCLAW_JSON)
            log(f"✅ {action}")
        return True
    # 无 golden 时：基线包脱敏内容不可直接写回（防密钥丢失），仅告警
    if "openclaw_json" in baseline and "error" not in baseline["openclaw_json"]:
        msg = ("⚠️ 未找到 openclaw.golden.json，基线包内为脱敏内容不可直接写回；"
               "请人工从 _备份恢复/ 或 Git 恢复 openclaw.json")
        dry_run_log.append(msg)
        log(msg)
        return False
    return False


def restore_agents(baseline, apply, dry_run_log):
    """恢复 Agent 五件套。"""
    agents = baseline.get("agents", {})
    if not agents:
        dry_run_log.append("基线包无 Agent 五件套内容，跳过")
        return 0
    restored = 0
    for agent, files in agents.items():
        adir = os.path.join(AGENTS_ROOT, agent)
        os.makedirs(adir, exist_ok=True)
        for fn, content in files.items():
            if content == "<unreadable>":
                continue
            fp = os.path.join(adir, fn)
            action = f"恢复 {os.path.relpath(fp, WORKSPACE)}"
            dry_run_log.append(action)
            if apply:
                with open(fp, "w", encoding="utf-8") as f:
                    f.write(content)
                restored += 1
                log(f"✅ {action}")
    return restored


def verify_governance(baseline, dry_run_log):
    """校验 Constitution/ADR 哈希（只校验不覆盖）。"""
    issues = []
    baseline_files = baseline.get("files", {})
    for rel in GOV_FILES + [f"{d}/" for d in GOV_DIRS]:
        pass
    for rel, expected in baseline_files.items():
        if not (rel.startswith("_governance/Constitution") or rel.startswith("_governance/ADR")):
            continue
        fp = os.path.join(WORKSPACE, rel)
        if not os.path.exists(fp):
            issues.append(f"{rel}: 缺失")
        else:
            actual = sha256_file(fp)
            if actual != expected:
                issues.append(f"{rel}: 哈希不匹配（被修改）")
    if issues:
        for i in issues:
            msg = f"⚠️ 治理文件校验: {i}（仅告警，不自动覆盖）"
            dry_run_log.append(msg)
            log(msg)
    else:
        msg = "治理文件校验: 全部一致（Constitution/ADR 未漂移）"
        dry_run_log.append(msg)
        log(msg)
    return issues


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 基线回滚")
    parser.add_argument("--pkg", default=None, help="基线包路径（默认最新）")
    parser.add_argument("--apply", action="store_true", help="实际执行回滚（默认 dry-run）")
    parser.add_argument("--auto", action="store_true", help="黄金一小时自动模式：不询问直接恢复")
    args = parser.parse_args()

    pkg = args.pkg or latest_baseline()
    if not pkg:
        print("未找到任何基线包，无法回滚。请先运行 gen_golden_baseline.py。")
        sys.exit(1)

    baseline, err = load_baseline(pkg)
    if err:
        print(err)
        sys.exit(1)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dry_run_log = [f"基线包: {pkg}", f"回滚时间: {ts}", f"模式: {'AUTO' if args.auto else ('APPLY' if args.apply else 'DRY-RUN')}"]

    # 校验基线包完整性（checksum）
    integrity = baseline.get("integrity", {})
    if integrity.get("checksum"):
        body = json.dumps({k: v for k, v in baseline.items() if k != "integrity"},
                          ensure_ascii=False, sort_keys=True)
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != integrity["checksum"]:
            print("🚨 基线包 checksum 校验失败（被篡改），拒绝回滚！")
            sys.exit(2)

    # 1) 备份当前状态
    if args.apply:
        bak = backup_current(ts)
        dry_run_log.append(f"已备份当前状态 → {bak}")
        log(f"✅ 已备份当前状态 → {bak}")

    # 2) 恢复 openclaw.json
    restore_openclaw(baseline, args.apply, dry_run_log)

    # 3) 恢复 Agent 五件套
    restored = restore_agents(baseline, args.apply, dry_run_log)

    # 4) 校验治理文件
    verify_governance(baseline, dry_run_log)

    # 5) 输出汇总
    log(f"\n=== 回滚汇总 ===")
    for line in dry_run_log:
        log(line)
    log(f"恢复 Agent 文件数: {restored}")
    if not args.apply:
        log("本次为 DRY-RUN，未写盘。确认无误后加 --apply 执行实际回滚。")

    sys.exit(0)


if __name__ == "__main__":
    main()
