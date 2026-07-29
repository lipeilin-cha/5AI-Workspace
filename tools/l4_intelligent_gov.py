#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw L4: 智能治理脚本 (v1.0)
功能：Auto-Tagging, Stale Content Detection, Placeholder Hunting
层级：L4 (Intelligent Governance)
依赖：ruamel.yaml, re, datetime, collections
"""

import os
import re
import sys
import io
from pathlib import Path
from datetime import datetime
from collections import Counter
from ruamel.yaml import YAML

VAULT_PATH = Path(os.getcwd())
DRY_RUN = "--dry-run" in sys.argv


class IntelligentGovernance:
    """智能治理引擎"""

    def __init__(self):
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.suggestions = []
        self.stale_files = []
        self.placeholder_files = []
        self.exclude = {".git", "_staging", "tools", ".obsidian", "memory", "_archive",
                        "__pycache__", "node_modules"}

    def auto_tag(self, file_path, content, fm):
        """基于内容和路径自动推断标签"""
        if not isinstance(fm, dict):
            return

        current_tags = set(fm.get("tags", []) or [])
        suggested_tags = set()

        path_str = str(file_path).lower()
        if "procurement" in path_str:
            suggested_tags.add("procurement")
        if "contract" in path_str:
            suggested_tags.add("contract")
        if "adr" in path_str:
            suggested_tags.add("adr")
        if "governance" in path_str:
            suggested_tags.add("governance")
        if "template" in path_str or "\u6a21\u677f" in path_str:
            suggested_tags.add("template")
        if "moc" in path_str:
            suggested_tags.add("moc")
        if "redirect" in path_str:
            suggested_tags.add("redirect")

        if "\u4e0d\u53ef\u6297\u529b" in content:
            suggested_tags.add("force-majeure")
        if "\u9a8c\u6536" in content:
            suggested_tags.add("acceptance")

        if fm.get("status") == "pending":
            suggested_tags.add("pending-review")
        if fm.get("status") == "deprecated":
            suggested_tags.add("deprecated")

        new_tags = suggested_tags - current_tags
        if new_tags:
            self.suggestions.append({
                "file": str(file_path.relative_to(VAULT_PATH)),
                "type": "AUTO_TAG",
                "action": f"Add tags: {', '.join(sorted(new_tags))}",
                "confidence": "High" if len(new_tags) <= 3 else "Medium"
            })
            if not DRY_RUN:
                fm["tags"] = sorted(list(current_tags.union(new_tags)))
                self._write_frontmatter(file_path, content, fm)

    def detect_stale_content(self, file_path, fm):
        """检测陈旧的 Pending 文件"""
        if not isinstance(fm, dict):
            return
        if fm.get("status") != "pending":
            return

        updated_str = fm.get("updated") or fm.get("created")
        if not updated_str:
            return

        try:
            updated_str = str(updated_str).strip()
            if "-" in updated_str:
                updated_date = datetime.strptime(updated_str, "%Y-%m-%d")
            else:
                updated_date = datetime.strptime(updated_str, "%Y%m%d")
            days_old = (datetime.now() - updated_date).days
            if days_old > 30:
                self.stale_files.append({
                    "file": str(file_path.relative_to(VAULT_PATH)),
                    "age_days": days_old,
                    "last_updated": updated_str
                })
        except ValueError:
            pass

    def hunt_placeholders(self, file_path, content):
        """狩猎占位符（响应 L3 的 282 SENS-001 警告）"""
        patterns = [
            "\u5f85\u8865\u5145", "\u5f85\u5b8c\u5584", "TODO", "FIXME", "XXX",
            r"\s*\{\{[^}]+\}\}\s*", "\u4e34\u65f6"
        ]
        found = []
        for pattern in patterns:
            try:
                if re.search(pattern, content, re.IGNORECASE):
                    found.append(pattern)
            except re.error:
                pass

        if found:
            self.placeholder_files.append({
                "file": str(file_path.relative_to(VAULT_PATH)),
                "patterns": found[:3]
            })

    def _write_frontmatter(self, file_path, content, fm):
        """辅助函数：写回 Frontmatter"""
        try:
            fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
            if fm_match:
                buf = io.StringIO()
                self.yaml.dump(fm, buf)
                new_fm = buf.getvalue().strip()
                new_content = f"---\n{new_fm}\n---\n{content[fm_match.end():]}"
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
        except Exception as e:
            print(f"  [ERR] Write failed {file_path}: {e}")

    def scan(self):
        """主扫描循环"""
        print("[L4] Starting intelligent governance scan...")
        for md_file in VAULT_PATH.rglob("*.md"):
            if any(p in md_file.parts for p in self.exclude):
                continue
            try:
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()

                fm = {}
                fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
                if fm_match:
                    try:
                        fm = self.yaml.load(fm_match.group(1)) or {}
                    except Exception:
                        continue

                if isinstance(fm, dict):
                    self.auto_tag(md_file, content, fm)
                    self.detect_stale_content(md_file, fm)

                self.hunt_placeholders(md_file, content)

            except Exception as e:
                print(f"  [ERR] Scan failed {md_file}: {e}")

    def report(self):
        """生成智能治理报告"""
        print()
        print("=" * 60)
        print(" WinClaw L4 Intelligent Governance Report")
        print("=" * 60)
        print(f"  Auto-tag suggestions:    {len(self.suggestions)}")
        print(f"  Stale pending files:     {len(self.stale_files)}")
        print(f"  Placeholder files found: {len(self.placeholder_files)}")
        print("=" * 60)

        if self.suggestions:
            print("\n -- Auto-Tag Suggestions (Top 10) --")
            for sug in self.suggestions[:10]:
                print(f" [TAG] {sug['file']}")
                print(f"   -> {sug['action']} (Confidence: {sug['confidence']})")

        if self.stale_files:
            print("\n -- Stale Pending Files (Top 10) --")
            for stale in sorted(self.stale_files, key=lambda x: x["age_days"], reverse=True)[:10]:
                print(f" [STALE] {stale['file']} ({stale['age_days']} days old, last: {stale['last_updated']})")

        if self.placeholder_files:
            print("\n -- Placeholder Hunt Results (Top 10) --")
            for ph in self.placeholder_files[:10]:
                print(f" [PLACE] {ph['file']} -> Patterns: {ph['patterns']}")

    def run(self):
        mode = "DRY-RUN" if DRY_RUN else "EXECUTE"
        print(f"[L4] Starting intelligent governance... ({mode} mode)")
        self.scan()
        self.report()
        print("[L4] Scan complete.")
        if DRY_RUN:
            print("[INFO] Preview mode. Remove --dry-run to execute auto-tagging and cleanup.")


if __name__ == "__main__":
    ig = IntelligentGovernance()
    ig.run()
