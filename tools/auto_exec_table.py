#!/usr/bin/env python3
"""WinClaw v1.5 — 为原子化条款表添加 auto_executable 列"""

import os, re

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
ATOMIC_DIR = os.path.join(WINCLAW_HOME, "_approved", "whitepaper", "atomic")

def process_table(content):
    """在表格中增加第6列 "自动执行"，对有验证命令的行标记 ✓"""
    lines = content.split("\n")
    new_lines = []
    in_table = False
    header_done = False
    for line in lines:
        # 检测表格头
        if line.strip().startswith("|") and ("验证命令" in line or "验证命令" in line):
            in_table = True
            header_done = False

        if in_table and not header_done:
            # 表头行 — 添加第6列
            if line.strip().startswith("|") and not line.strip().startswith("|:"):
                # 检查是否是分隔行
                if re.match(r'^\|[\s:|-]+\|$', line):
                    new_lines.append(line.rstrip() + " 自动执行 |")
                    header_done = True
                    continue
                else:
                    # 表头行，添加列
                    new_lines.append(line.rstrip() + " auto_executable |")
                    continue

        if in_table and line.strip().startswith("|"):
            # 检查是否是分隔行
            if re.match(r'^\|[\s:|-]+\|$', line) and not header_done:
                new_lines.append(line.rstrip() + " 自动执行 |")
                header_done = True
                continue
            elif re.match(r'^\|[\s:|-]+\|$', line):
                new_lines.append(line)
                continue

            # 数据行 — 检查是否有验证命令
            parts = [p.strip() for p in line.split("|")]
            # 判断是否有 验证命令列（第6列，索引5）
            has_cmd = False
            if len(parts) >= 6:
                cmd_col = parts[5].strip()
                if cmd_col and cmd_col not in ["验证命令", ""]:
                    has_cmd = True
            if has_cmd:
                new_lines.append(line.rstrip() + " ✓ |")
            else:
                new_lines.append(line.rstrip() + "   |")

        else:
            if not line.strip().startswith("|"):
                in_table = False
                header_done = False
            new_lines.append(line)
    return "\n".join(new_lines)

def main():
    files = sorted(os.listdir(ATOMIC_DIR))
    total_rows = 0
    for fname in files:
        fpath = os.path.join(ATOMIC_DIR, fname)
        content = open(fpath, encoding="utf-8").read()
        new_content = process_table(content)
        if new_content != content:
            open(fpath, "w", encoding="utf-8").write(new_content)
            # 统计标记行数
            marked = new_content.count(" ✓ |")
            total_rows += marked
            print(f"  {fname}: marked {marked} rows")
    print(f"\n总计标记: {total_rows} 条 auto_executable 条目")

if __name__ == "__main__":
    main()
