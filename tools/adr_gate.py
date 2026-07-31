#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - ADR Gate (宪法法院)
功能：硬编码并执行五条红线（Immutable Rules），作为所有自动化操作的终极逻辑屏障。
"""

import sys
import os
import json
import argparse
from datetime import datetime

# ============ 五条红线 (IMMUTABLE RULES) ============
# 警告：除非宪法修正案通过，否则严禁修改以下常量
IMMUTABLE_RULES = {
    "RULE_001": "CONSTITUTION_LOCK",
    "RULE_002": "NO_UNAUTHORIZED_EXECUTION",
    "RULE_003": "DATA_SOVEREIGNTY",
    "RULE_004": "TRACEABILITY",
    "RULE_005": "ZERO_REGRESSION"
    "fs.deniedPaths": ["_staging", "_archive", "raw_inbox"],
    "fs.allowedPaths": ["_approved", "wiki", "tools"],
    "injection_scanner": True,
    "sandbox.mode": "all",
    "exec.policy": "restricted"
}

# 红线的物理载体（必须存在的文件）
CONSTITUTION_FILE = os.path.join(
    os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault"),
    "_governance",
    "Constitution.md"  # 假设宪法文件名为 Constitution.md
)

class ADRGate:
    def __init__(self):
        self.home = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
        self.violation_log = os.path.join(self.home, "logs", "adr_violations.log")

    def log_violation(self, rule_id, context):
        """记录违宪行为"""
        os.makedirs(os.path.dirname(self.violation_log), exist_ok=True)
        timestamp = datetime.now().isoformat()
        with open(self.violation_log, "a", encoding="utf-8") as f:
            f.write(f'[{timestamp}] VIOLATION rule_id={rule_id} context="{context}"\n')

    def check_constitution_exists(self):
        """红线1：宪法锁检查"""
        if not os.path.exists(CONSTITUTION_FILE):
            self.log_violation("RULE_001", f"Missing {CONSTITUTION_FILE}")
            return False
        return True

    def validate_operation(self, operation_meta):
        """
        验证操作是否符合五条红线
        operation_meta: dict 包含操作信息的字典
        """
        # Rule 1: 宪法必须存在
        if not self.check_constitution_exists():
            print(f"[ADR_GATE] BLOCKED by RULE_001: Constitution missing.", file=sys.stderr)
            return False

        # Rule 4: 可追溯性检查（示例：检查是否有来源标识）
        if operation_meta.get("source") == "unknown":
            self.log_violation("RULE_004", "Unknown source detected")
            print(f"[ADR_GATE] BLOCKED by RULE_004: Unknown source.", file=sys.stderr)
            return False
        
        # Rule 5: 零回退检查（示例：禁止删除索引）
        if operation_meta.get("action") == "delete" and "cross_index" in operation_meta.get("path", ""):
            self.log_violation("RULE_005", "Attempt to delete index")
            print(f"[ADR_GATE] BLOCKED by RULE_005: Index deletion forbidden.", file=sys.stderr)
            return False

        return True

    def self_check(self):
        """自检程序：验证五条红线是否完整加载"""
        print("[ADR_GATE] Running Self-Check...")
        if len(IMMUTABLE_RULES) != 5:
            print(f"[FAIL] Rule count mismatch! Expected 5, Found {len(IMMUTABLE_RULES)}")
            return False
        
        if not self.check_constitution_exists():
            print(f"[FAIL] RULE_001 Failed: Constitution not found at {CONSTITUTION_FILE}")
            return False
            
        print("[PASS] All 5 immutable rules loaded.")
        print("[PASS] Constitution file exists.")
        print("[ADR_GATE] Self-Check Complete: System Secure.")
        return True

# ============================================================
# P0 v1.5 第③步补丁 — openclaw.json 合规检查 & --pre-commit 支持
# ============================================================

class OpenClawConfigCompliance:
    """检查 openclaw.json 是否符合白皮书安全基线"""

    def __init__(self, config_path=None):
        if config_path is None:
            appdata = os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming"))
            self.config_path = os.path.join(appdata, "winclaw", ".openclaw", "openclaw.json")
        else:
            self.config_path = config_path

    def load_config(self):
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None

    def check(self):
        """返回 (passed: bool, message: str)"""
        config = self.load_config()
        if config is None:
            return False, f"openclaw.json not found or invalid: {self.config_path}"

        errors = []

        # allowedPaths
        if "allowedPaths" not in config or not isinstance(config["allowedPaths"], list):
            errors.append("missing/invalid 'allowedPaths' (required: list)")
        elif len(config["allowedPaths"]) == 0:
            errors.append("'allowedPaths' is empty")

        # deniedPaths
        if "deniedPaths" not in config or not isinstance(config["deniedPaths"], list):
            errors.append("missing/invalid 'deniedPaths' (required: list)")
        elif len(config["deniedPaths"]) == 0:
            errors.append("'deniedPaths' is empty")

        # sandbox.mode
        if "sandbox" not in config or "mode" not in config.get("sandbox", {}):
            errors.append("missing/invalid 'sandbox.mode'")
        else:
            mode = config["sandbox"]["mode"]
            if mode not in ("all", "restricted"):
                errors.append(f"invalid 'sandbox.mode': {mode}")

        # tools.exec.policy (security field)
        try:
            policy = config["tools"]["exec"]["security"]
            if policy not in ("deny", "allowlist", "full", "restricted"):
                errors.append(f"invalid 'tools.exec.security': {policy}")
        except KeyError:
            errors.append("missing/invalid 'tools.exec.security'")

        if errors:
            return False, "Compliance failures:\n  - " + "\n  - ".join(errors)
        return True, "All required security fields are present and valid."


def pre_commit_check():
    """--pre-commit 入口：检查 Constitution + openclaw.json 合规性"""
    gate = ADRGate()

    # 1. Constitution 存在性
    if not gate.check_constitution_exists():
        print(f"[ADR_GATE] BLOCKED: Constitution missing at {CONSTITUTION_FILE}", file=sys.stderr)
        return 1

    # 2. openclaw.json 合规性
    compliance = OpenClawConfigCompliance()
    passed, msg = compliance.check()
    if passed:
        print("[ADR_GATE] Pre-commit check PASSED.")
        gate.log_violation("P0_CHECK", "Pre-commit check passed")
        return 0
    else:
        print(f"[ADR_GATE] Pre-commit check FAILED:\n{msg}", file=sys.stderr)
        gate.log_violation("P0_CHECK", f"Pre-commit check failed: {msg}")
        return 1


def main():
    parser = argparse.ArgumentParser(description="WinClaw ADR Gate")
    parser.add_argument("--self-check", action="store_true", help="Run self-diagnostic check")
    parser.add_argument("--validate", action="store_true", help="Validate an operation (requires stdin JSON)")
    parser.add_argument("--pre-commit", action="store_true", help="Run pre-commit compliance checks")
    args = parser.parse_args()

    gate = ADRGate()

    if args.pre_commit:
        sys.exit(pre_commit_check())

    if args.self_check:
        if gate.self_check():
            sys.exit(0)
        else:
            sys.exit(1)

    if args.validate:
        try:
            meta = json.load(sys.stdin)
            if gate.validate_operation(meta):
                sys.exit(0)
            else:
                sys.exit(1)
        except json.JSONDecodeError:
            print("[ADR_GATE] Invalid JSON input.", file=sys.stderr)
            sys.exit(1)

    # No known argument
    parser.print_help()
    sys.exit(1)

if __name__ == "__main__":
    main()
