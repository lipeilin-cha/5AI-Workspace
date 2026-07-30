import os
import re
import json
from pathlib import Path

VAULT_PATH = Path("C:/WinClaw_Vault")
REPORT_PATH = VAULT_PATH / "_metrics/reports/moc_audit.json"

results = {
    "mocs_found": [],
    "orphaned_nodes": [],
    "invalid_mocs": [] # 缺少 relates/relates_core 的 MOC
}

md_files = list(VAULT_PATH.rglob("*.md"))
ignore_dirs = {'_archive', '.git', '.obsidian'}

for md_file in md_files:
    if any(part in ignore_dirs for part in md_file.parts):
        continue
        
    content = md_file.read_text(encoding="utf-8", errors="ignore")
    
    # 判断是否是 MOC (包含 MOC 关键词或特定 Frontmatter)
    is_moc = "MOC" in md_file.name.upper() or re.search(r"^#\s*.*MOC", content, re.MULTILINE)
    
    if is_moc:
        results["mocs_found"].append(str(md_file.relative_to(VAULT_PATH)))
        # 检查是否有双重链接 (relates 和 relates_core)
        has_relates = re.search(r"relates\s*:", content)
        has_relates_core = re.search(r"relates_core\s*:", content)
        if not (has_relates and has_relates_core):
            results["invalid_mocs"].append(str(md_file.relative_to(VAULT_PATH)))

# 简单的孤立节点检测 (没有被任何文件链接的文件)
# 注意: 这是一个简化版，真实场景需要构建完整图谱
linked_targets = set()
for md_file in md_files:
    if any(part in ignore_dirs for part in md_files.parts):
        continue
    content = md_file.read_text(encoding="utf-8", errors="ignore")
    links = re.findall(r"\[\[(.*?)\]\]", content)
    for link in links:
        linked_targets.add(link.split("#")[0].split("|")[0].strip())

for md_file in md_files:
    if any(part in ignore_dirs for part in md_file.parts):
        continue
    # 排除根目录文件和 MOC 自身
    if md_file.parent == VAULT_PATH and "README" not in md_file.name:
         continue
    if md_file.stem not in linked_targets and "MOC" not in md_file.name.upper():
        results["orphaned_nodes"].append(str(md_file.relative_to(VAULT_PATH)))

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[MOC Auditor] Audit complete. Found {len(results['mocs_found'])} MOCs, {len(results['orphaned_nodes'])} orphans.")
