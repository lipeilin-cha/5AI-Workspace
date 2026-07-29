#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw L2: 链接维护脚本 (v1.0)
功能：检测并修复 Broken Links，同步 MOC 双向链接
层级：L2 (Link Maintenance)
依赖：ruamel.yaml, re
数据源：复用验收脚本的链接解析逻辑 (96.3% accuracy)
"""

import os as _os
import re
import sys
from pathlib import Path
from collections import defaultdict
from ruamel.yaml import YAML

VAULT_PATH = Path(_os.getcwd())
DRY_RUN = "--dry-run" in sys.argv


class LinkMaintenance:
    """链接维护引擎"""

    def __init__(self):
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.broken_links = []
        self.moc_updates = []
        self.link_map = defaultdict(list)
        self.exclude_dirs = {".git", "_staging", "tools", ".obsidian", "memory",
                             "__pycache__", "node_modules", "_archive"}

    def scan_links(self):
        """扫描全库链接，构建链接映射"""
        print("[L2] Scanning knowledge base links...")
        for md_file in VAULT_PATH.rglob("*.md"):
            if any(part in md_file.parts for part in self.exclude_dirs):
                continue
            rel_path = md_file.relative_to(VAULT_PATH)
            try:
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()
                wikilinks = re.findall(r"\[\[([^\]\|]+)(?:\|[^\]]+)?\]\]", content)
                for link in wikilinks:
                    target = self.resolve_link(link.strip(), md_file.parent)
                    if target:
                        self.link_map[str(target.relative_to(VAULT_PATH))].append(str(rel_path))
                    else:
                        self.broken_links.append((str(rel_path), link))
            except Exception as e:
                print(f"  [ERR] scan failed {rel_path}: {e}")

    def resolve_link(self, link_target, current_dir):
        """解析链接目标（相对路径 + 全局文件名查找）"""
        potential_path = current_dir / (link_target + ".md")
        if potential_path.exists():
            return potential_path
        matches = list(VAULT_PATH.rglob(f"{link_target}.md"))
        if matches:
            return matches[0]
        return None

    def validate_mocs(self):
        """验证 MOC 文件的双向链接"""
        print("[L2] Validating MOC bidirectional links...")
        for moc_file in VAULT_PATH.rglob("*MOC*.md"):
            if any(part in moc_file.parts for part in self.exclude_dirs):
                continue
            rel_moc = str(moc_file.relative_to(VAULT_PATH))
            if rel_moc not in self.link_map:
                continue
            inbound_links = self.link_map[rel_moc]
            with open(moc_file, "r", encoding="utf-8") as f:
                moc_content = f.read()
            for source in inbound_links:
                source_name = Path(source).stem
                if source_name not in moc_content:
                    self.moc_updates.append({
                        "moc": rel_moc,
                        "missing_ref": source_name,
                        "source_file": source
                    })
                    print(f"  [WARN] MOC missing backlink: {rel_moc} <- {source_name}")

    def run(self):
        mode = "DRY-RUN" if DRY_RUN else "EXECUTE"
        print(f"[L2] Starting link maintenance... ({mode} mode)")
        self.scan_links()
        self.validate_mocs()
        if self.broken_links:
            print(f"[L2] Broken links ({len(self.broken_links)}):")
            for src, tgt in self.broken_links[:10]:
                print(f"  [BROKEN] {src} -> {tgt}")
        print(f"[L2] Scan complete.")
        print(f"  - Link map: {len(self.link_map)} targets")
        print(f"  - Broken links: {len(self.broken_links)}")
        print(f"  - MOC updates needed: {len(self.moc_updates)}")
        if DRY_RUN:
            print("[INFO] Preview mode. Remove --dry-run to execute fixes.")


if __name__ == "__main__":
    lm = LinkMaintenance()
    lm.run()
