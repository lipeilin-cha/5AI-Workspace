#!/usr/bin/env python3
"""WinClaw v1.5 — 为 _approved/ 下 .md 文件添加 ADM 三字段 Frontmatter
操作：扫描 _approved/（跳过 whitepaper/atomic/），若文件已有 adm.id 则跳过，
否则根据所在目录推断 adm.type / adm.domain / 生成 adm.id，追加到 Frontmatter。
"""

import os, re, sys
from pathlib import Path

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED = os.path.join(WINCLAW_HOME, "_approved")
SKIP_DIRS = {"atomic"}  # 跳过原子化条款表目录

# 类型推断规则
TYPE_MAP = {
    "模板": "template",
    "合同": "template",
    "规则": "rule",
    "审核": "checklist",
    "法规": "rule",
    "制度": "rule",
    "规范": "rule",
    "经验": "checklist",
    "指南": "checklist",
    "检查": "checklist",
    "清单": "checklist",
    "标准": "schema",
    "格式": "schema",
    "配置": "schema",
    "架构": "schema",
}

DOMAIN_MAP = {
    "contract": "governance",
    "contract_mgmt": "governance",
    "procurement": "governance",
    "bidding": "governance",
    "finance": "governance",
    "whitepaper": "knowledge",
    "system": "ops",
    "security": "security",
}

COUNTERS = {}

def infer_type(path: str) -> str:
    p = path.replace("\\", "/")
    for kw, t in sorted(TYPE_MAP.items(), key=lambda x: -len(x[0])):
        if kw in p:
            return t
    return "rule"

def infer_domain(path: str) -> str:
    p = path.replace("\\", "/")
    for kw, d in DOMAIN_MAP.items():
        if kw in p:
            return d
    return "knowledge"

def generate_adm_id(path: str, ftype: str) -> str:
    p = path.replace("\\", "/")
    # 取路径中业务域缩写
    parts = p.split("/")
    domain_abbr = "gen"
    for part in parts:
        if "contract" in part:
            domain_abbr = "ctr"
        elif "procurement" in part or "采购" in part:
            domain_abbr = "pro"
        elif "bidding" in part or "投标" in part:
            domain_abbr = "bid"
        elif "finance" in part or "经营" in part or "财务" in part:
            domain_abbr = "fin"
        elif "whitepaper" in part or "白皮" in part:
            domain_abbr = "wp"
    COUNTERS[domain_abbr] = COUNTERS.get(domain_abbr, 0) + 1
    return f"ADM-{ftype}-{domain_abbr}-{COUNTERS[domain_abbr]:04d}"

def add_adm_to_frontmatter(content: str, fm_end: int, adm_id: str, adm_type: str, adm_domain: str) -> str:
    """在 Frontmatter 结束标记 --- 之前插入 ADM 字段"""
    adm_block = f"adm.id: {adm_id}\nadm.type: {adm_type}\nadm.domain: {adm_domain}\n"
    insert_pos = content.rfind("---", 0, fm_end)
    if insert_pos == -1:
        return content
    # 找到 --- 之前的位置
    before = content[:insert_pos]
    after = content[insert_pos:]
    if "adm.id:" in before or "adm.id:" in after[:100]:
        return content  # 已有 ADM 字段
    # 插入到 --- 之前
    new_content = before + adm_block + after
    return new_content

def process_files():
    count = 0
    skip = 0
    adm_done = 0
    all_md = list(Path(APPROVED).rglob("*.md"))
    total = len(all_md)
    print(f"[ADM] 共扫描到 {total} 个 .md 文件")

    for i, md in enumerate(all_md):
        rel = md.relative_to(WINCLAW_HOME).as_posix()
        parent_dir = md.parent.name
        if parent_dir in SKIP_DIRS:
            skip += 1
            continue

        content = md.read_text(encoding="utf-8")
        if not content.startswith("---"):
            skip += 1
            continue

        # 检查是否已有 adm.id
        if "adm.id:" in content[:500]:
            adm_done += 1
            continue

        fm_end = content.find("---", 3)
        if fm_end == -1:
            skip += 1
            continue

        path_str = str(md)
        adm_type = infer_type(path_str)
        adm_domain = infer_domain(path_str)
        adm_id = generate_adm_id(path_str, adm_type)

        new_content = add_adm_to_frontmatter(content, fm_end, adm_id, adm_type, adm_domain)
        if new_content != content:
            md.write_text(new_content, encoding="utf-8")
            count += 1

        if (i + 1) % 100 == 0:
            print(f"[ADM] 进度: {i+1}/{total}, 已添加: {count}")

    print(f"\n[ADM] 完成: 添加 {count} 个, 已有ADM跳过 {adm_done} 个, 跳过非Frontmatter {skip} 个")

if __name__ == "__main__":
    process_files()
