#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw L3: 内容合规审计 (v1.0)
功能：ADM 三字段强制 + 采购模板业务逻辑 + 敏感词扫描
层级：L3 (Content Compliance)
依赖：ruamel.yaml, re
输出：人类可读报告 + JSON Lines (CI 模式)
"""

import os
import re
import sys
import json
from pathlib import Path
from ruamel.yaml import YAML

VAULT_PATH = Path(os.getcwd())
DRY_RUN = "--dry-run" in sys.argv
CI_MODE = os.environ.get('CI') is not None


class ContentCompliance:
    """内容合规引擎"""

    def __init__(self):
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.issues = []
        self.stats = {"scanned": 0, "passed": 0, "failed": 0, "warned": 0}
        self.exclude = {".git", "_staging", "tools", ".obsidian", "memory", "_archive", "__pycache__", "node_modules"}

    def check_adr_compliance(self, file_path, fm):
        """ADM 三字段强制检查 (P0-7.1)"""
        if "ADR-" not in file_path.name:
            return

        required = {"decision": "one-line decision", "alternatives": "alternatives list", "consequences": "consequences"}
        missing = []
        for field, desc in required.items():
            val = fm.get(field) if isinstance(fm, dict) else None
            if val is None:
                missing.append(field)
            elif isinstance(val, str) and val.strip() in ("", "待补充决策内容", "待补充后果分析"):
                missing.append(field)

        if missing:
            self.issues.append({
                "file": str(file_path.relative_to(VAULT_PATH)),
                "level": "ERROR",
                "rule": "ADM-001",
                "msg": f"ADR missing/placeholder: {', '.join(missing)}"
            })
            self.stats["failed"] += 1
        else:
            self.stats["passed"] += 1

    def check_procurement_template(self, file_path, content):
        """采购模板业务逻辑检查"""
        if "procurement" not in str(file_path):
            return
        if "模板" not in file_path.name and "TEMPLATE" not in file_path.name:
            return

        rel = str(file_path.relative_to(VAULT_PATH))

        # Rule 1: missing placeholders
        has_placeholder = bool(re.search(r"\{\{[^}]+\}\}", content))
        if not has_placeholder:
            self.issues.append({
                "file": rel, "level": "WARN", "rule": "PROC-001",
                "msg": "Procurement template missing dynamic placeholders (e.g. {{amount}}, {{date}})"
            })
            self.stats["warned"] += 1

        # Rule 2: force majeure for contracts
        if "\u5408\u540c" in file_path.name and "\u4e0d\u53ef\u6297\u529b" not in content:
            self.issues.append({
                "file": rel, "level": "WARN", "rule": "PROC-002",
                "msg": "Contract template missing force majeure clause keyword"
            })
            self.stats["warned"] += 1

        # Rule 3: missing amount field
        if "\u5408\u540c" in file_path.name and not re.search(r"[\xa5\$]?\s*\d+[\d,\.]*\s*(\u4e07|\u5143|\u5343|\u4ebf)?", content):
            self.issues.append({
                "file": rel, "level": "INFO", "rule": "PROC-003",
                "msg": "Contract template no amount field detected (may be acceptable)"
            })

    def check_sensitive_terms(self, file_path, content):
        """Sensitive term scanning"""
        sensitive = ["TODO", "FIXME", "XXX", "\u4e34\u65f6", "\u968f\u4fbf\u5199", "\u5360\u4f4d", "TBD"]
        found = [s for s in sensitive if s in content]
        if found:
            self.issues.append({
                "file": str(file_path.relative_to(VAULT_PATH)),
                "level": "WARN", "rule": "SENS-001",
                "msg": f"Sensitive markers found: {', '.join(found)}"
            })
            self.stats["warned"] += 1

    def scan(self):
        """Main scan loop"""
        print("[L3] Scanning content compliance...")
        for md_file in VAULT_PATH.rglob("*.md"):
            if any(p in md_file.parts for p in self.exclude):
                continue
            self.stats["scanned"] += 1
            try:
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()

                # Parse frontmatter
                fm = {}
                fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
                if fm_match:
                    try:
                        fm = self.yaml.load(fm_match.group(1)) or {}
                    except Exception:
                        fm = {}

                # Run checks
                if isinstance(fm, dict):
                    self.check_adr_compliance(md_file, fm)
                self.check_procurement_template(md_file, content)
                self.check_sensitive_terms(md_file, content)

            except Exception as e:
                self.issues.append({
                    "file": str(md_file.relative_to(VAULT_PATH)),
                    "level": "ERROR", "rule": "SYS-001",
                    "msg": f"Read failed: {e}"
                })

    def report(self):
        """Generate audit report"""
        print()
        print("=" * 60)
        print(" WinClaw L3 Content Compliance Audit")
        print("=" * 60)
        print(f"  Files scanned:  {self.stats['scanned']}")
        print(f"  ADR compliant:  {self.stats['passed']}")
        print(f"  ADR failed:     {self.stats['failed']}")
        print(f"  Warnings:       {self.stats['warned']}")
        print(f"  Total issues:   {len(self.issues)}")
        print("=" * 60)

        if self.issues:
            print()
            print(" -- Issue Details --")
            for i, issue in enumerate(self.issues[:30], 1):
                icon = "[ERR]" if issue["level"] == "ERROR" else "[WARN]"
                icon = "[INFO]" if issue["level"] == "INFO" else icon
                print(f"  {icon} [{issue['rule']}] {issue['file']}")
                print(f"     -> {issue['msg']}")
            if len(self.issues) > 30:
                print(f"  ... and {len(self.issues) - 30} more issues")

        print("=" * 60)

        if CI_MODE:
            for issue in self.issues:
                print(json.dumps(issue, ensure_ascii=False))

    def run(self):
        mode = "DRY-RUN" if DRY_RUN else "EXECUTE"
        print(f"[L3] Starting content compliance audit... ({mode} mode)")
        self.scan()
        self.report()
        print("[L3] Audit complete.")


if __name__ == "__main__":
    cc = ContentCompliance()
    cc.run()
