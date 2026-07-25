#!/usr/bin/env python3
"""Debug: test template writing"""
content = open(r'C:\WinClaw_Vault\_staging\contract_mgmt\03_合同模板\①物资采购合同\制式版\①物资采购合同（制式版）.md', encoding='utf-8').read()
rest = content[3:]
end_idx = rest.find('\n---')
body = rest[end_idx+4:]
print("Body length:", len(body))
print("Body starts:", repr(body[:80]))
print("Body ends:", repr(body[-80:]))

new_fm = (
    "---\n"
    "id: contract-template-物资采购-制式版\n"
    "title: 物资采购合同（制式版）\n"
    "type: template\n"
    "status: approved\n"
    "owner: contract\n"
    "created: 2026-07-10\n"
    "updated: 2026-07-10\n"
    'tags: ["合同管理", "合同模板", "物资采购", "制式版"]\n'
    "related: []\n"
    "reviewed_by: system-analyst\n"
    "reviewed_date: 2026-07-24\n"
    "---"
)
full = new_fm + "\n" + body
print("Full length:", len(full))

fpath = r'C:\WinClaw_Vault\_approved\contract_mgmt\template-01-物资采购合同-制式版-20260710.md'
with open(fpath, 'w', encoding='utf-8') as f:
    f.write(full)

import os
written = os.path.getsize(fpath)
print("Bytes on disk:", written)

verify = open(fpath, encoding='utf-8').read()
print("Re-read:", len(verify), "bytes")
print("Contains 采购协议:", "采购协议" in verify)
print("Contains 附件四:", "附件四" in verify)
print("Contains 协议编号:", "协议编号" in verify)
