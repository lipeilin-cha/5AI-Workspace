import os
import re
import json
from pathlib import Path

VAULT_PATH = Path("C:/WinClaw_Vault")
REPORT_PATH = VAULT_PATH / "_metrics/reports/moc_audit.json"

results = {
    "mocs_found": [],
    "orphaned_nodes": [],
    "invalid_mocs": []
}

ignore_dirs = {'_archive', '.git', '.obsidian', 'node_modules'}
md_files = list(VAULT_PATH.rglob("*.md"))

# 收集所有被链接的目标
linked_targets = set()
for md_file in md_files:
    if any(part in ignore_dirs for part in md_file.parts):
        continue
    content = md_file.read_text(encoding="utf-8", errors="ignore")
    links = re.findall(r"\[\[(.*?)\]\]", content)
    for link in links:
        target = link.split("#")[0].split("|")[0].strip()
        if target:
            linked_targets.add(target)

# 审计 MOC 和孤立节点
for md_file in md_files:
    if any(part in ignore_dirs for part in md_file.parts):
        continue
    
    rel_path = str(md_file.relative_to(VAULT_PATH))
    content = md_file.read_text(encoding="utf-8", errors="ignore")
    
    # 判断是否是 MOC
    is_moc = "MOC" in md_file.name.upper() or re.search(r"^#\s*.*MOC", content, re.MULTILINE)
    
    if is_moc:
        results["mocs_found"].append(rel_path)
        has_relates = re.search(r"relates\s*:", content, re.IGNORECASE)
        has_relates_core = re.search(r"relates_core\s*:", content, re.IGNORECASE)
        if not (has_relates and has_relates_core):
            results["invalid_mocs"].append(rel_path)
    
    # 判断孤立节点（不在 MOC 中，且不是根目录文件）
    stem = md_file.stem
    if stem not in linked_targets and "MOC" not in md_file.name.upper() and md_file.parent == VAULT_PATH:
        if stem not in ["README", "CHANGELOG", "LICENSE"]:
             results["orphaned_nodes"].append(rel_path)

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[MOC AUDITOR] FIXED. Found {len(results['mocs_found'])} MOCs, {len(results['orphaned_nodes'])} orphans.")

