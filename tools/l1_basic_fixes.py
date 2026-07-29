#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw L1: 基础修复脚本 (v1.0)
功能：使用 ruamel.yaml 结构化修复 Frontmatter
层级：L1 (Basic Fixes)
依赖：pip install ruamel.yaml
"""

import os
import sys
from datetime import datetime

try:
    from ruamel.yaml import YAML
except ImportError:
    print("[ERROR] ruamel.yaml not installed. Run: pip install ruamel.yaml")
    sys.exit(1)

VAULT_PATH = os.getcwd()
TIMESTAMP = datetime.now().strftime("%Y-%m-%d")
DRY_RUN = "--dry-run" in sys.argv
SKIP_DIRS = {"_staging", ".git", "_archive", "tools", "__pycache__", "node_modules", ".obsidian", "memory"}

yaml_parser = YAML()
yaml_parser.preserve_quotes = True
yaml_parser.indent(mapping=2, sequence=2, offset=0)


def fix_frontmatter(file_path):
    """使用 ruamel.yaml 结构化修复 Frontmatter"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        print(f"  [ERR] 读取失败 {file_path}: {e}")
        return False

    if not content.startswith("---\n"):
        return False

    parts = content.split("\n---\n", 1)
    if len(parts) < 2:
        return False

    fm_text = parts[0].replace("---\n", "")
    body = parts[1] if len(parts) > 1 else ""

    try:
        fm_data = yaml_parser.load(fm_text)
    except Exception as e:
        print(f"  [ERR] YAML 解析失败 {file_path}: {e}")
        return False

    if not isinstance(fm_data, dict):
        return False

    modified = False
    defaults = {
        "created": TIMESTAMP,
        "status": "pending",
        "type": "document",
        "domain": "general",
    }
    for field, default in defaults.items():
        if field not in fm_data or not fm_data[field]:
            fm_data[field] = default
            modified = True

    if "tags" in fm_data and fm_data["tags"] is None:
        fm_data["tags"] = []
        modified = True

    if not modified:
        return False

    if DRY_RUN:
        print(f"  [DRY] 将修复: {os.path.relpath(file_path, VAULT_PATH)}")
        return True

    try:
        from io import StringIO

        buf = StringIO()
        yaml_parser.dump(fm_data, buf)
        new_fm = buf.getvalue().strip()
        new_content = f"---\n{new_fm}\n---\n{body}"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"  [FIX] 修复: {os.path.relpath(file_path, VAULT_PATH)}")
        return True
    except Exception as e:
        print(f"  [ERR] 写入失败 {file_path}: {e}")
        return False


def main():
    mode = "DRY-RUN" if DRY_RUN else "EXECUTE"
    print(f"[L1] 启动基础修复扫描... ({mode} 模式)")
    fixed_count = 0
    error_count = 0

    for root, dirs, files in os.walk(VAULT_PATH):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for file in files:
            if file.endswith(".md"):
                file_path = os.path.join(root, file)
                try:
                    if fix_frontmatter(file_path):
                        fixed_count += 1
                except Exception as e:
                    error_count += 1
                    print(f"  [ERR] 异常 {file_path}: {e}")

    print(f"[L1] 扫描完成: 修复 {fixed_count} 个, 错误 {error_count} 个")
    if DRY_RUN:
        print("[INFO] 预览模式，未实际修改文件。去掉 --dry-run 执行实际修复。")


if __name__ == "__main__":
    main()
