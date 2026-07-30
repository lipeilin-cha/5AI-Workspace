#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
log_cleaner.py - 日志清理

功能：
1. 删除超过 30 天的日志文件
2. 压缩超过 7 天的日志文件
3. 防止日志占满磁盘

用法：
    python log_cleaner.py              # 执行清理
    python log_cleaner.py --days 60    # 删除 60 天前的日志
    python log_cleaner.py --dry-run    # 模拟执行
"""

import os
import sys
import time
import gzip
import shutil
from pathlib import Path
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_DIR = os.path.join(WINCLAW_HOME, "logs")
RETENTION_DAYS = 30
COMPRESS_DAYS = 7

def get_file_age_days(filepath):
    """获取文件年龄（天）"""
    mtime = os.path.getmtime(filepath)
    return (time.time() - mtime) / 86400

def compress_file(filepath):
    """压缩文件"""
    compressed_path = filepath + ".gz"
    try:
        with open(filepath, "rb") as f_in:
            with gzip.open(compressed_path, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)
        os.remove(filepath)
        return True
    except Exception as e:
        print(f"  [WARN] 压缩失败 {filepath}: {e}")
        return False

def clean_logs(dry_run=False, retention_days=RETENTION_DAYS, compress_days=COMPRESS_DAYS):
    """清理日志"""
    if not os.path.exists(LOG_DIR):
        print(f"[INFO] 日志目录不存在: {LOG_DIR}")
        return

    print(f"[INFO] 扫描日志目录: {LOG_DIR}")
    print(f"[INFO] 保留天数: {retention_days} 天")
    print(f"[INFO] 压缩天数: {compress_days} 天")
    if dry_run:
        print("[INFO] DRY-RUN 模式: 仅模拟，不实际操作")
    print()

    deleted = 0
    compressed = 0
    total_size = 0
    freed_size = 0

    for root, dirs, files in os.walk(LOG_DIR):
        for f in files:
            filepath = os.path.join(root, f)
            try:
                age_days = get_file_age_days(filepath)
                size = os.path.getsize(filepath)
                total_size += size

                # 删除超过保留天数的文件
                if age_days > retention_days:
                    if not dry_run:
                        os.remove(filepath)
                        freed_size += size
                    deleted += 1
                    print(f"  [DELETE] {f} ({age_days:.1f} 天)")

                # 压缩超过压缩天数的文件
                elif age_days > compress_days and not f.endswith(".gz"):
                    if not dry_run:
                        if compress_file(filepath):
                            freed_size += size * 0.7  # 估算压缩节省
                            compressed += 1
                    else:
                        compressed += 1
                    print(f"  [COMPRESS] {f} ({age_days:.1f} 天)")

            except Exception as e:
                print(f"  [ERROR] {f}: {e}")

    print()
    print(f"[统计]")
    print(f"  扫描文件: {len([f for f in os.listdir(LOG_DIR) if os.path.isfile(os.path.join(LOG_DIR, f))])}")
    print(f"  删除文件: {deleted}")
    print(f"  压缩文件: {compressed}")
    print(f"  释放空间: {freed_size / 1024 / 1024:.2f} MB")

    if dry_run:
        print("[INFO] DRY-RUN 完成，未实际修改任何文件")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="日志清理工具")
    parser.add_argument("--days", type=int, default=RETENTION_DAYS, help=f"保留天数 (默认 {RETENTION_DAYS})")
    parser.add_argument("--dry-run", action="store_true", help="模拟执行")
    parser.add_argument("--compress-days", type=int, default=COMPRESS_DAYS, help=f"压缩天数 (默认 {COMPRESS_DAYS})")
    args = parser.parse_args()

    clean_logs(
        dry_run=args.dry_run,
        retention_days=args.days,
        compress_days=args.compress_days
    )

if __name__ == "__main__":
    main()
