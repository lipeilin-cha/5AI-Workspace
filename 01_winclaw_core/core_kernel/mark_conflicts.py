#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mark_conflicts.py — 为 55 个冲突文件添加 has_structural_conflict 标记
"""

import os, re, yaml, shutil
from datetime import datetime
from pathlib import Path

APPROVED = Path(r"C:\WinClaw_Vault\_approved")
BACKUP = Path(r"C:\WinClaw_Vault\_archive\conflict_mark_backup")
REPORT = Path(r"C:\WinClaw_Vault\_metrics\conflicts\conflict_report_20260726_070415.md")
FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)


def collect_conflict_files(report_path):
    """从报告中提取所有唯一冲突文件路径（适配双反斜杠格式）"""
    text = report_path.read_text(encoding="utf-8")
    files = set()
    # 匹配 'C:\\WinClaw_Vault\\_approved\\...'
    for m in re.finditer(r"'((?:[A-Z]:\\\\)[^']+?\.md)'", text):
        p = m.group(1).replace("\\\\", "\\")
        if os.path.exists(p) and "\\_approved\\" in p:
            files.add(p)
    return sorted(files)


def add_field(fpath, field, value):
    text = fpath.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    if not m:
        return False
    fm = yaml.safe_load(m.group(1))
    if fm is None:
        return False
    if fm.get(field) == value:
        return False
    fm[field] = value
    new_yaml = yaml.dump(fm, allow_unicode=True, sort_keys=False, default_flow_style=False).strip()
    new_text = f"---\n{new_yaml}\n---{text[m.end():]}"
    fpath.write_text(new_text, encoding="utf-8")
    return True


def main():
    files = collect_conflict_files(REPORT)
    print(f"[mark_conflicts] 发现 {len(files)} 个唯一冲突文件")
    if not files:
        print("[mark_conflicts] 无文件需处理")
        return

    BACKUP.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_dir = BACKUP / ts
    bak_dir.mkdir(parents=True, exist_ok=True)

    for f in files:
        src = Path(f)
        rel = src.relative_to(APPROVED)
        dst = bak_dir / rel.parent
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst / src.name)

    print(f"[mark_conflicts] 备份至: {bak_dir} ({len(files)} 个文件)")

    marked = 0
    skipped = 0
    for f in files:
        p = Path(f)
        if add_field(p, "has_structural_conflict", True):
            marked += 1
            print(f"  + {p.name}")
        else:
            skipped += 1

    print(f"\n[mark_conflicts] 完成: {marked} 标记, {skipped} 跳过")


if __name__ == "__main__":
    main()
