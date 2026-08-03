import os
import re
import json
from pathlib import Path

# ============================================================
# link_validator_v2.py — 断链校验器 v2.1（Obsidian 语义升级版）
# 2026-08-03 升级（审计修复 P0-2）：
#   1. 支持 Obsidian wikilink 无扩展名自动补 .md（[[KNOWLEDGE]] -> KNOWLEDGE.md）
#   2. 支持版本号文件名（MOC-v1.0 不会被 Path.suffix 误判为 .0 扩展名）
#   3. 支持同域优先消歧（bidding/FAQ 指向 bidding/03_经验库/FAQ.md）
#   4. 支持带路径目标 basename 匹配（contract_mgmt/合同MOC -> _approved/contract_mgmt/合同MOC.md）
#   5. 排除 _metrics/backups、_archive、.git、.obsidian、node_modules、.venv、.learnings
# 用法不变： uv run python -X utf8 tools/link_validator_v2.py
# ============================================================

VAULT_PATH = Path("C:/WinClaw_Vault")
REPORT_PATH = VAULT_PATH / "_metrics/reports/link_validation_v2.json"
IGNORE_DIRS = {'_archive', '.git', '.obsidian', 'node_modules', '.venv', '.learnings', '_metrics', 'ADR归档', '执行报告归档'}
HISTORICAL_PREFIX = "Historical_"
REAL_EXTS = {'.md', '.png', '.jpg', '.jpeg', '.gif', '.pdf', '.json', '.yaml', '.yml',
             '.docx', '.xlsx', '.pptx', '.csv', '.txt', '.svg', '.webp', '.xls', '.doc', '.ppt'}

results = {
    "valid_links": 0,
    "broken_links": [],
    "folder_links": [],
    "historical_links": [],
    "ambiguous_links": [],
}

def is_real_ext(t):
    return Path(t).suffix.lower() in REAL_EXTS

def domain_of(rel):
    parts = rel.replace("\\", "/").split("/")
    for i, p in enumerate(parts):
        if p in ("_approved", "_governance") and i + 1 < len(parts):
            return parts[i + 1]
    return ""

# 全库 .md 索引（同 stem 文件列表）
md_index = {}
for p in VAULT_PATH.rglob("*.md"):
    if any(part in IGNORE_DIRS for part in p.parts):
        continue
    md_index.setdefault(p.stem.lower(), []).append(p)

def resolve(src_rel, target):
    """Obsidian 语义解析，返回相对 vault 路径；None=断链；AMBIG: 前缀=歧义"""
    t = target.split("#")[0].split("|")[0].strip()
    if not t or t.endswith("/"):
        return None
    src_file = VAULT_PATH / src_rel
    # 1) 相对当前文件目录（原样、补 .md）
    for cand in [src_file.parent / t, src_file.parent / (t + ".md")]:
        if cand.exists() and cand.is_file() and not any(x in IGNORE_DIRS for x in cand.parts):
            return str(cand.relative_to(VAULT_PATH))
    # 2) 相对库根（原样、补 .md）
    for cand in [VAULT_PATH / t, VAULT_PATH / (t + ".md")]:
        if cand.exists() and cand.is_file() and not any(x in IGNORE_DIRS for x in cand.parts):
            return str(cand.relative_to(VAULT_PATH))
    # 3) 全库文件名匹配（无真实扩展名时）
    if not is_real_ext(t):
        base = t[:-3] if t.lower().endswith(".md") else t
        bname = Path(base).name
        key = bname.lower()
        hits = md_index.get(key, [])
        if len(hits) == 1:
            return str(hits[0].relative_to(VAULT_PATH))
        if len(hits) > 1:
            # 同域优先
            dom = domain_of(src_rel)
            for h in hits:
                if dom and domain_of(str(h.relative_to(VAULT_PATH))) == dom:
                    return str(h.relative_to(VAULT_PATH))
            # 路径前缀匹配
            tpath = base.replace("\\", "/").lstrip("./")
            for h in hits:
                hrel = str(h.relative_to(VAULT_PATH)).replace("\\", "/")
                if tpath in hrel:
                    return hrel
            return f"AMBIG:{len(hits)}:{t}"
    return None

md_files = [p for p in VAULT_PATH.rglob("*.md") if not any(part in IGNORE_DIRS for part in p.parts)]

for md_file in md_files:
    content = md_file.read_text(encoding="utf-8", errors="ignore")
    rel = str(md_file.relative_to(VAULT_PATH))
    # Obsidian 语义：先剥离行内代码块（反引号包裹内容不解析为 wikilink）与围栏代码块
    content = re.sub(r"`[^`]*`", "", content)
    content = re.sub(r"```.*?```", "", content, flags=re.S)
    links = re.findall(r"\[\[(.*?)\]\]", content)

    for link in links:
        link_clean = link.split("#")[0].split("|")[0].strip()

        if link_clean.endswith("/"):
            results["folder_links"].append({"source": rel, "target": link_clean, "severity": "FAIL"})
            continue

        if HISTORICAL_PREFIX in link_clean:
            results["historical_links"].append({"source": rel, "target": link_clean, "severity": "EXEMPT"})
            continue

        r = resolve(rel, link_clean)
        if r is None:
            results["broken_links"].append({"source": rel, "target": link_clean, "severity": "FAIL"})
        elif r.startswith("AMBIG:"):
            results["ambiguous_links"].append({"source": rel, "target": link_clean, "severity": "AMBIG", "detail": r})
        else:
            results["valid_links"] += 1

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"[LINK VALIDATOR v2.1] SCAN COMPLETE. Found {len(results['broken_links'])} broken, "
      f"{len(results['folder_links'])} folder, {len(results['historical_links'])} historical, "
      f"{len(results['ambiguous_links'])} ambiguous, {results['valid_links']} valid.")
