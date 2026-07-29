"""Link validator v2 - uses cross_index for accurate WikiLink validation."""
import json
import re
from pathlib import Path
from datetime import datetime

BASE = Path(r"C:\WinClaw_Vault")
INDEX = BASE / "cross_index" / "index.json"
TS = datetime.now().strftime("%Y%m%d_%H%M%S")
REPORT = BASE / "_metrics" / "reports" / f"link_validation_{TS}.md"

print("Loading index...")
with open(INDEX, "r", encoding="utf-8") as f:
    index_data = json.load(f)

# Build lookup set: path, path without .md, filename stem
index_set = set()
for p in index_data.keys():
    index_set.add(p)
    if p.endswith(".md"):
        index_set.add(p[:-3])
        name = Path(p).stem
        index_set.add(name)
print(f"Indexed {len(index_set)} items.")

def check_link(target):
    """Check if a [[WikiLink]] target is valid."""
    target = target.split("|")[0].strip()
    if not target:
        return False
    # Exact match
    if target in index_set:
        return True
    # Try with .md suffix
    if not target.endswith(".md") and (target + ".md") in index_set:
        return True
    # Try stripping .md
    if target.endswith(".md") and target[:-3] in index_set:
        return True
    return False

total = 0
valid = 0
broken_list = []

for md_file in (BASE / "_approved").rglob("*.md"):
    try:
        content = md_file.read_text(encoding="utf-8")
    except Exception:
        continue
    for m in re.findall(r"\[\[([^\]]+)\]\]", content):
        total += 1
        if check_link(m):
            valid += 1
        else:
            if len(broken_list) < 100:
                broken_list.append(f"{md_file.relative_to(BASE)} -> [[{m}]]")

rate = (valid / total * 100) if total else 0

with open(REPORT, "w", encoding="utf-8") as f:
    f.write(f"# 链接验证报告 ({TS})\n\n")
    f.write(f"- 扫描文件数: {len(list((BASE / '_approved').rglob('*.md')))}\n")
    f.write(f"- 链接总数: {total}\n")
    f.write(f"- 有效链接: {valid}\n")
    f.write(f"- 有效率: {rate:.1f}%\n")
    f.write(f"- 断链数: {len(broken_list)}\n\n")
    if broken_list:
        f.write("## 断链详情（前100条）\n")
        for b in broken_list:
            f.write(f"- {b}\n")
    else:
        f.write("## 无断链 ✅\n")

print(f"Rate: {rate:.1f}% ({valid}/{total})")
print(f"Report: {REPORT}")
