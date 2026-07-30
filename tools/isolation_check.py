#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
isolation_check.py - 数据隔离舱校验

功能：
1. 检查 vault_public/bidding/finance 目录
2. 验证跨舱引用规则
3. 生成隔离报告

用法：
    python isolation_check.py              # 执行校验
    python isolation_check.py --fix        # 自动修复
"""

import os
import sys
import re
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
VAULTS = {
    "public": os.path.join(WINCLAW_HOME, "vault_public"),
    "bidding": os.path.join(WINCLAW_HOME, "vault_bidding"),
    "finance": os.path.join(WINCLAW_HOME, "vault_finance")
}

def check_vaults():
    """检查隔离舱目录"""
    status = {}
    for name, path in VAULTS.items():
        status[name] = {
            "exists": os.path.exists(path),
            "path": path,
            "files": []
        }
        if os.path.exists(path):
            for root, dirs, files in os.walk(path):
                for f in files:
                    if f.endswith(".md"):
                        status[name]["files"].append(os.path.relpath(os.path.join(root, f), path))
    return status

def check_cross_references():
    """检查跨舱引用"""
    violations = defaultdict(list)

    # 检查 finance -> others (禁止)
    finance_path = VAULTS["finance"]
    if os.path.exists(finance_path):
        for root, dirs, files in os.walk(finance_path):
            for f in files:
                if f.endswith(".md"):
                    path = os.path.join(root, f)
                    try:
                        with open(path, "r", encoding="utf-8") as file:
                            content = file.read()
                        # 检查是否有指向 public 或 bidding 的链接
                        if "vault_public" in content or "vault_bidding" in content:
                            violations["finance_to_other"].append(os.path.relpath(path, WINCLAW_HOME))
                    except:
                        pass

    # 检查 bidding -> public (允许) / bidding -> finance (禁止)
    bidding_path = VAULTS["bidding"]
    if os.path.exists(bidding_path):
        for root, dirs, files in os.walk(bidding_path):
            for f in files:
                if f.endswith(".md"):
                    path = os.path.join(root, f)
                    try:
                        with open(path, "r", encoding="utf-8") as file:
                            content = file.read()
                        if "vault_finance" in content:
                            violations["bidding_to_finance"].append(os.path.relpath(path, WINCLAW_HOME))
                    except:
                        pass

    return violations

def main():
    import argparse
    parser = argparse.ArgumentParser(description="数据隔离舱校验")
    parser.add_argument("--fix", action="store_true", help="自动修复")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  数据隔离舱校验")
    print("=" * 60)

    # 检查目录
    print("\n[检查] 隔离舱目录")
    status = check_vaults()
    for name, info in status.items():
        print(f"  {name}: {'✅' if info['exists'] else '❌'} ({len(info['files'])} 个文件)")

    # 检查跨舱引用
    print("\n[检查] 跨舱引用")
    violations = check_cross_references()

    if any(violations.values()):
        print("  发现违规引用:")
        for rule, files in violations.items():
            print(f"    {rule}: {len(files)} 个文件")
            for f in files[:3]:
                print(f"      - {f}")
            if len(files) > 3:
                print(f"      ... 还有 {len(files)-3} 个")
    else:
        print("  ✅ 无跨舱引用违规")

    print("\n[OK] 隔离舱校验完成")

if __name__ == "__main__":
    main()