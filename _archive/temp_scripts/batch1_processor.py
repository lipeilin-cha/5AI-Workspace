#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, re, sys

BASE = r"C:\WinClaw_Vault"
SRC = os.path.join(BASE, "_staging", "contract_mgmt")
DST = os.path.join(BASE, "_approved", "contract_mgmt")
os.makedirs(DST, exist_ok=True)

# Set stdout encoding to utf-8
sys.stdout.reconfigure(encoding='utf-8')

batch = [
    (r"01_基础库\七阶段流程SOP.md",        "rule",  "七阶段流程SOP",         "2026-07-24", "approved", ["合同管理", "SOP", "审核流程"]),
    (r"01_基础库\公司信息.md",              "note",  "公司信息",              "2026-05-29", "approved", ["合同管理", "公司信息"]),
    (r"01_基础库\合同分类与模板映射.md",      "rule",  "合同分类与模板映射",    "2026-05-29", "approved", ["合同管理", "分类", "模板映射"]),
    (r"01_基础库\合同台账字段定义.md",        "rule",  "合同台账字段定义",      "2026-06-02", "approved", ["合同管理", "台账", "字段定义"]),
    (r"01_基础库\合同编码体系.md",            "rule",  "合同编码体系",          "2026-05-29", "approved", ["合同管理", "编码"]),
    (r"01_基础库\术语与定义.md",              "note",  "合同术语与定义",        "2026-05-29", "approved", ["合同管理", "术语"]),
    (r"02_规则库\审核标准\01-物资采购审核标准.md",       "rule", "物资采购审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "物资采购"]),
    (r"02_规则库\审核标准\02-设备采购审核标准.md",       "rule", "设备采购审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "设备采购"]),
    (r"02_规则库\审核标准\03-设备维修审核标准.md",       "rule", "设备维修审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "设备维修"]),
    (r"02_规则库\审核标准\04-零星工程维修审核标准.md",   "rule", "零星工程维修审核标准",   "2026-05-29", "approved", ["合同管理", "审核标准", "零星工程"]),
    (r"02_规则库\审核标准\05-检测技术服务审核标准.md",   "rule", "检测技术服务审核标准",   "2026-05-29", "approved", ["合同管理", "审核标准", "检测技术"]),
    (r"02_规则库\审核标准\06-运输服务审核标准.md",       "rule", "运输服务审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "运输服务"]),
    (r"02_规则库\审核标准\07-处置服务审核标准.md",       "rule", "处置服务审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "处置服务"]),
    (r"02_规则库\审核标准\08-劳务服务审核标准.md",       "rule", "劳务服务审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "劳务服务"]),
    (r"02_规则库\审核标准\09-劳务派遣审核标准.md",       "rule", "劳务派遣审核标准",       "2026-05-29", "approved", ["合同管理", "审核标准", "劳务派遣"]),
]

results = []
errors = []

for src_rel, type_, topic, date_str, status, tags in batch:
    src_path = os.path.join(SRC, src_rel)
    if not os.path.exists(src_path):
        errors.append(src_rel)
        print(f"[MISS] {src_rel}")
        continue
    
    # New filename
    dc = date_str.replace("-", "")
    safe_t = re.sub(r'[\\/*?:"<>|]', '', topic)
    new_name = f"{type_}-{safe_t}-{dc}.md"
    dst_path = os.path.join(DST, new_name)
    
    try:
        with open(src_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Strip old Frontmatter
        body = re.sub(r'^---[\s\S]*?---\s*\n?', '', content, count=1).strip()
        
        # Build new Frontmatter
        safe_id = re.sub(r'[^\w\u4e00-\u9fff_-]', '', topic)
        tag_str = ", ".join(f'"{t}"' for t in tags)
        fm = f"""---
id: contract-{safe_id}
title: {topic}
type: {type_}
status: {status}
owner: contract
created: {date_str}
updated: {date_str}
tags: [{tag_str}]
related: []
reviewed_by: system-analyst
reviewed_date: 2026-07-24
---"""
        
        new_content = fm + "\n\n" + body
        
        with open(dst_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        results.append((src_rel, new_name, type_, status))
        print(f"[OK] {src_rel} -> {new_name}")
        
    except Exception as e:
        errors.append(f"{src_rel}: {e}")
        print(f"[ERR] {src_rel}: {e}")

print()
print("=== Batch 1 Summary ===")
print(f"Processed: {len(results)}/{len(batch)}")
print(f"Errors: {len(errors)}")
print()
for r in results:
    print(f"  {r[2]:8s} | {r[3]:10s} | {r[1]}")
if errors:
    print()
    print("=== Errors ===")
    for e in errors:
        print(f"  {e}")
