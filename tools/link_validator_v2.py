import os
import re
import json
from pathlib import Path

VAULT_PATH = Path("C:/WinClaw_Vault")
REPORT_PATH = VAULT_PATH / "_metrics/reports/link_validation_v2.json"
IGNORE_DIRS = {'_archive', '.git', '.obsidian', 'node_modules'}
HISTORICAL_PREFIX = "Historical_"

results = {
    "valid_links": 0,
    "broken_links": [],
    "folder_links": [], # 专门收集 [[../dir/]]
    "historical_links": [] # 专门收集 Historical_* 的豁免
}

md_files = [p for p in VAULT_PATH.rglob("*.md") if not any(part in IGNORE_DIRS for part in p.parts)]

for md_file in md_files:
    content = md_file.read_text(encoding="utf-8", errors="ignore")
    # 匹配 [[...]] 格式的 WikiLinks
    links = re.findall(r"\[\[(.*?)\]\]", content)
    
    for link in links:
        # 清理锚点和显示文本
        link_clean = link.split("#")[0].split("|")[0].strip()
        
        # 规则1: 检测文件夹链接 (以 / 结尾)
        if link_clean.endswith("/"):
            results["folder_links"].append({
                "source": str(md_file.relative_to(VAULT_PATH)),
                "target": link_clean,
                "severity": "FAIL" # v1.6 规范要求指向 MOC
            })
            continue
            
        # 规则2: 检测 Historical 豁免
        if HISTORICAL_PREFIX in link_clean:
            results["historical_links"].append({
                "source": str(md_file.relative_to(VAULT_PATH)),
                "target": link_clean,
                "severity": "EXEMPT" # 豁免，不算 FAIL
            })
            continue

        # 规则3: 常规文件解析
        # 尝试解析相对路径
        target_path = (md_file.parent / link_clean).resolve()
        # 尝试解析绝对路径 (相对于 Vault)
        if not target_path.exists():
            target_path = (VAULT_PATH / link_clean).resolve()
            
        if target_path.exists() and target_path.is_file():
            results["valid_links"] += 1
        else:
            results["broken_links"].append({
                "source": str(md_file.relative_to(VAULT_PATH)),
                "target": link_clean,
                "severity": "FAIL"
            })

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[LINK VALIDATOR] SCAN COMPLETE. Found {len(results['broken_links'])} broken, {len(results['folder_links'])} folder, {len(results['historical_links'])} historical.")

