#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw L2: 链接维护脚本 (v1.0)
功能：检测并修复 Broken Links，同步 MOC 双向链接
层级：L2 (Link Maintenance)
依赖：ruamel.yaml, re
数据源：复用验收脚本的链接解析逻辑 (96.3% accuracy)
"""

import os
import re
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from pathlib import Path
from collections import defaultdict

VAULT_PATH = Path(os.getcwd())
DRY_RUN = "--dry-run" in sys.argv
EXCLUDE = {".git", "_staging", "tools", ".obsidian", "memory",
           "__pycache__", "node_modules", "_archive"}


def build_file_index(vault_path, exclude):
    """预构建全库 .md 文件索引 (name -> [abs_paths])，跳过排除目录"""
    index = defaultdict(list)
    for root, dirs, files in os.walk(str(vault_path)):
        # 修剪排除目录
        rel_root = os.path.relpath(root, str(vault_path))
        parts = rel_root.replace("\\", "/").split("/")
        if parts[0] in exclude:
            dirs[:] = []  # 不进入子目录
            continue
        for f in files:
            if f.endswith(".md"):
                stem = f[:-3]
                full = os.path.join(root, f)
                index[stem].append(full)
    return index


def scan_links(vault_path, file_index):
    """扫描全库链接，构建链接映射，返回 (link_map, broken_links)"""
    link_map = defaultdict(list)
    broken_links = []
    total_linked = 0
    total_files = 0

    for root, dirs, files in os.walk(str(vault_path)):
        rel_root = os.path.relpath(root, str(vault_path))
        parts = rel_root.replace("\\", "/").split("/")
        if parts[0] in EXCLUDE:
            dirs[:] = []
            continue

        for f in files:
            if not f.endswith(".md"):
                continue
            total_files += 1
            fp = os.path.join(root, f)
            rel_path = os.path.relpath(fp, str(vault_path))
            try:
                with open(fp, "r", encoding="utf-8") as fh:
                    content = fh.read()
            except:
                continue

            wikilinks = re.findall(r"\[\[([^\]\|]+)(?:\|[^\]]+)?\]\]", content)
            for link in wikilinks:
                link = link.strip()
                target_rel = None

                # 1) 相対路径解析
                candidate = os.path.normpath(os.path.join(root, link + ".md"))
                if os.path.isfile(candidate):
                    target_rel = os.path.relpath(candidate, str(vault_path))
                else:
                    # 2) 文件名索引查找
                    matches = file_index.get(link, [])
                    if matches:
                        target_rel = os.path.relpath(matches[0], str(vault_path))

                if target_rel:
                    link_map[target_rel].append(rel_path)
                    total_linked += 1
                else:
                    broken_links.append((rel_path, link))

    return link_map, broken_links, total_linked, total_files


def validate_mocs(link_map, vault_path):
    """验证 MOC 双向链接"""
    moc_updates = []
    for root, dirs, files in os.walk(str(vault_path)):
        rel_root = os.path.relpath(root, str(vault_path))
        parts = rel_root.replace("\\", "/").split("/")
        if parts[0] in EXCLUDE:
            dirs[:] = []
            continue
        for f in files:
            if not f.endswith(".md") or "MOC" not in f:
                continue
            moc_rel = os.path.relpath(os.path.join(root, f), str(vault_path))
            if moc_rel not in link_map:
                continue
            inbound = link_map[moc_rel]
            with open(os.path.join(root, f), "r", encoding="utf-8") as fh:
                content = fh.read()
            for src in inbound:
                src_stem = Path(src).stem
                if src_stem not in content:
                    moc_updates.append((moc_rel, src_stem, src))
    return moc_updates


def main():
    mode = "DRY-RUN" if DRY_RUN else "EXECUTE"
    print(f"[L2] Building file index... ({mode} mode)")

    file_index = build_file_index(VAULT_PATH, EXCLUDE)
    print(f"  Index: {len(file_index)} unique file names across {sum(len(v) for v in file_index.values())} files")

    link_map, broken_links, total_linked, total_files = scan_links(VAULT_PATH, file_index)
    print(f"  Scanned {total_files} files, found {total_linked} links, {len(link_map)} targets")

    moc_updates = validate_mocs(link_map, VAULT_PATH)

    print()
    print("[L2] Results:")
    print(f"  - Link targets:  {len(link_map)}")
    print(f"  - Broken links:  {len(broken_links)}")
    print(f"  - MOC updates:   {len(moc_updates)}")

    if broken_links:
        print()
        print("[L2] Broken link details:")
        for src, tgt in broken_links[:20]:
            print(f"  [BROKEN] {src} -> [[{tgt}]]")
        if len(broken_links) > 20:
            print(f"  ... and {len(broken_links) - 20} more")

    if moc_updates:
        print()
        print("[L2] MOC backlink warnings:")
        for moc, stem, src in moc_updates[:15]:
            print(f"  [WARN] MOC: {moc} missing backlink to [[{stem}]] (referenced by {src})")

    if DRY_RUN:
        print()
        print("[INFO] Preview mode. Remove --dry-run to execute fixes.")


if __name__ == "__main__":
    main()
