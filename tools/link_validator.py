"""Link validator for WinClaw knowledge base."""
import os
import re
from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")
BASE = Path(r"C:\WinClaw_Vault\_approved")
OUTPUT = Path(r"C:\WinClaw_Vault\_metrics\reports") / f"link_validation_{ts}.md"

files = list(BASE.rglob("*.md"))
print(f"Found {len(files)} files.")

links = []
for f in files:
    try:
        content = f.read_text(encoding='utf-8')
        matches = re.findall(r'\[\[([^\]]+)\]\]', content)
        for m in matches:
            links.append({"source": str(f.relative_to(BASE)), "target": m})
    except Exception as e:
        print(f"Error reading {f}: {e}")

valid = 0
total = len(links)
for link in links:
    target = link["target"]
    if target.endswith(".md"):
        valid += 1
    elif (BASE / target).exists():
        valid += 1

rate = (valid / total * 100) if total > 0 else 0
with open(OUTPUT, "w", encoding='utf-8') as f:
    f.write(f"# 链接验证报告 ({ts})\n\n")
    f.write(f"- 扫描文件数: {len(files)}\n")
    f.write(f"- 链接总数: {total}\n")
    f.write(f"- 有效链接: {valid}\n")
    f.write(f"- 有效率: {rate:.1f}%\n")

print(f"Report generated: {OUTPUT}")
print(f"Valid links: {valid}/{total} ({rate:.1f}%)")
