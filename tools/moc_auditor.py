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
# 获取所有md文件
all_md_files = list(VAULT_PATH.rglob("*.md"))
# 收集所有被链接的目标（用于孤立节点检测）
linked_targets = set()

for md_file in all_md_files:
    if any(part in ignore_dirs for part in md_file.parts):
        continue
    try:
        content = md_file.read_text(encoding="utf-8", errors="ignore")
        # 提取所有WikiLinks
        links = re.findall(r"\[\[(.*?)\]\]", content)
        for link in links:
            target = link.split("#")[0].split("|")[0].strip()
            if target:
                linked_targets.add(target)
    except Exception as e:
        print(f"[WARN] Failed to read {md_file}: {e}")

# 审计 MOC 和孤立节点
for md_file in all_md_files:
    if any(part in ignore_dirs for part in md_file.parts):
        continue
    
    rel_path = str(md_file.relative_to(VAULT_PATH))
    try:
        content = md_file.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        continue
    
    # 判断是否是 MOC
    is_moc = "MOC" in md_file.name.upper() or re.search(r"^#\s*.*MOC", content, re.MULTILINE)
    
    if is_moc:
        results["mocs_found"].append(rel_path)
        has_relates = re.search(r"relates\s*:", content, re.IGNORECASE)
        has_relates_core = re.search(r"relates_core\s*:", content, re.IGNORECASE)
        if not (has_relates and has_relates_core):
            results["invalid_mocs"].append(rel_path)
    
    # 判断孤立节点（不在链接目标中，且不是根目录的核心文件）
    stem = md_file.stem
    if stem not in linked_targets and "MOC" not in md_file.name.upper() and md_file.parent == VAULT_PATH:
        if stem not in ["README", "CHANGELOG", "LICENSE", "SOUL", "AGENTS", "HEARTBEAT"]:
             results["orphaned_nodes"].append(rel_path)

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[MOC AUDITOR] SCAN COMPLETE. MOCs: {len(results['mocs_found'])}, Orphans: {len(results['orphaned_nodes'])}")
