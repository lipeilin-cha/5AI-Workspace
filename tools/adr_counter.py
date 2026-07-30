import os
import re
import json
from pathlib import Path

VAULT_PATH = Path("C:/WinClaw_Vault")
ADR_DIR = VAULT_PATH / "_governance/ADR"
REPORT_PATH = VAULT_PATH / "_metrics/reports/adr_count.json"

results = {
    "total_adrs": 0,
    "active_adrs": 0,
    "draft_adrs": 0,
    "missing_numbers": [],
    "adr_list": []
}

adr_files = list(ADR_DIR.glob("ADR-*.md"))
adr_numbers = []

for adr_file in adr_files:
    results["total_adrs"] += 1
    results["adr_list"].append(adr_file.name)
    
    content = adr_file.read_text(encoding="utf-8", errors="ignore")
    # 提取编号
    match = re.search(r"ADR-(\d{4}-\d{3})", adr_file.name)
    if match:
        adr_numbers.append(int(match.group(1).split("-")[1]))
    
    # 检查状态
    if re.search(r"status:\s*active", content):
        results["active_adrs"] += 1
    elif re.search(r"status:\s*draft", content):
        results["draft_adrs"] += 1

# 检查连续性
if adr_numbers:
    adr_numbers.sort()
    full_set = set(range(min(adr_numbers), max(adr_numbers) + 1))
    current_set = set(adr_numbers)
    results["missing_numbers"] = sorted(list(full_set - current_set))

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[ADR COUNTER] COUNT COMPLETE. Total: {results['total_adrs']}, Active: {results['active_adrs']}, Missing: {len(results['missing_numbers'])}")

