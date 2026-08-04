#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.2 - rollback_consolidation.py (Fixed Logic)
=====================================================
一键回滚到归集前状态

逻辑说明：
  备份清单（assets_manifest_*.json）记录每个文件的：
    - path: 原始路径（归集前的位置）
    - current_path: 归集后的当前位置
  回滚时：将文件从 current_path 移回 path，并清理 .alias 文件

用法：
  python tools/rollback_consolidation.py --list
  python tools/rollback_consolidation.py --restore <备份文件名>
  python tools/rollback_consolidation.py --latest
  python tools/rollback_consolidation.py --latest --dry-run
"""

import os
import sys
import json
import shutil
import argparse
from pathlib import Path
from datetime import datetime

WORKSPACE = Path(os.environ.get("WINCLAW_HOME", "C:/WinClaw_Vault"))
BACKUP_DIR = WORKSPACE / "_备份恢复" / "pre_consolidation"


def list_backups():
    """列出所有可用的备份"""
    if not BACKUP_DIR.exists():
        print("❌ 没有找到备份目录")
        return

    backups = sorted(BACKUP_DIR.glob("assets_manifest_*.json"), reverse=True)
    if not backups:
        print("❌ 没有找到任何备份")
        return

    print("📦 可用备份：")
    for b in backups:
        mtime = datetime.fromtimestamp(b.stat().st_mtime)
        size = b.stat().st_size
        print(f"  {b.name}  ({mtime.strftime('%Y-%m-%d %H:%M:%S')}, {size} 字节)")


def restore_from_manifest(manifest_path: Path, dry_run: bool = True):
    """从清单恢复文件"""
    print(f"\n📂 加载备份清单: {manifest_path.name}")

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    print(f"📊 共 {len(manifest)} 个文件记录")

    restored = 0
    errors = 0
    skipped = 0

    for item in manifest:
        original_path = WORKSPACE / item["path"]
        current_path = WORKSPACE / item.get("current_path", item["path"])

        if dry_run:
            print(f"  [DRY-RUN] {item['path']} ← {item.get('current_path', '(same)')}")
            restored += 1
            continue

        try:
            # 1. 删除原位置的 .alias 文件（如果存在）
            alias_path = original_path.with_suffix(original_path.suffix + ".alias")
            if alias_path.exists():
                alias_path.unlink()
                print(f"    ✓ 删除重定向: {alias_path.name}")

            # 2. 如果原位置已有文件（非 alias），先备份
            if original_path.exists():
                backup_path = original_path.with_suffix(original_path.suffix + ".bak_rollback")
                shutil.move(str(original_path), str(backup_path))
                print(f"    ⚠️ 原位置有文件，已备份: {backup_path.name}")

            # 3. 确保原位置父目录存在
            original_path.parent.mkdir(parents=True, exist_ok=True)

            # 4. 将文件从当前位置移回原位置
            if current_path.exists():
                shutil.move(str(current_path), str(original_path))
                print(f"    ✅ 已恢复: {original_path}")
                restored += 1
            else:
                print(f"    ❌ 当前位置文件不存在: {current_path}")
                errors += 1

        except Exception as e:
            print(f"    ❌ 恢复失败: {item['path']} - {e}")
            errors += 1

    print(f"\n📈 回滚统计: {restored} 成功, {skipped} 跳过, {errors} 失败")
    return restored, errors


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.2 归集回滚工具")
    parser.add_argument("--list", action="store_true", help="列出所有可用备份")
    parser.add_argument("--restore", type=str, help="指定备份文件名恢复")
    parser.add_argument("--latest", action="store_true", help="恢复最新的备份")
    parser.add_argument("--dry-run", action="store_true", help="预览恢复操作，不实际修改")
    args = parser.parse_args()

    if args.list:
        list_backups()
        sys.exit(0)

    # 确定要恢复的备份
    backup_file = None
    if args.restore:
        backup_file = BACKUP_DIR / args.restore
    elif args.latest:
        backups = sorted(BACKUP_DIR.glob("assets_manifest_*.json"), reverse=True)
        if backups:
            backup_file = backups[0]
        else:
            print("❌ 没有找到任何备份")
            sys.exit(1)
    else:
        print("❌ 请指定 --latest 或 --restore <文件名>")
        print("   使用 --list 查看可用备份")
        sys.exit(1)

    if not backup_file or not backup_file.exists():
        print(f"❌ 备份文件不存在: {backup_file}")
        sys.exit(1)

    print(f"🔄 准备回滚: {backup_file.name}")
    if args.dry_run:
        print("🔍 DRY-RUN 模式：仅预览，不实际修改")

    if not args.dry_run:
        confirm = input("确认回滚？这将移动文件并覆盖当前状态 (y/N): ")
        if confirm.lower() != "y":
            print("操作已取消")
            sys.exit(0)

    restore_from_manifest(backup_file, dry_run=args.dry_run)
    print("\n✅ 回滚流程结束")


if __name__ == "__main__":
    main()
