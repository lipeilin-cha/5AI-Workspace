# -*- coding: utf-8 -*-
"""
修复治理中枢MOC文件名 - 先修复Python编码环境
"""
import sys
import os

# 修复 Python 的 stdout 编码为 UTF-8
if sys.stdout.encoding and 'utf-8' not in sys.stdout.encoding.lower():
    sys.stdout.reconfigure(encoding='utf-8')

GOV_DIR = r"C:\WinClaw_Vault\_governance"

print("=== 扫描 _governance 目录 ===")
all_files = os.listdir(GOV_DIR)
for f in all_files:
    raw = f.encode('utf-8')
    print(f"  name={repr(f)} | bytes={raw.hex()} | len={len(f)}")
    if "MOC" in f:
        print(f"    ^^^ 包含 MOC 的文件!")

# 查找以 ?? 开头的文件
target_old = None
for f in os.listdir(GOV_DIR):
    raw_bytes = f.encode('utf-8')
    print(f"  检查: {raw_bytes.hex()} -> starts with 3f3f? {raw_bytes.startswith(b'\x3f\x3f')}")
    if raw_bytes.startswith(b'\x3f\x3f') and b'MOC' in raw_bytes:
        target_old = f
        print(f"\n=== 找到目标文件 ===")
        print(f"  原始名称: {repr(f)}")
        print(f"  原始字节: {raw_bytes.hex()}")
        break

if not target_old:
    print("\n❌ 未找到以 3f3f 开头的文件")
    sys.exit(1)

old_path = os.path.join(GOV_DIR, target_old)
new_name = "📜 治理中枢 MOC.md"
new_path = os.path.join(GOV_DIR, new_name)

print(f"\n=== 重命名 ===")
print(f"  FROM: {repr(target_old)}")
print(f"  TO:   {new_name}")

if os.path.exists(new_path):
    print(f"  ⚠️ 目标已存在，先备份")
    os.rename(new_path, new_path + ".bak")

os.rename(old_path, new_path)
print("  ✅ 重命名成功")

# 验证
print("\n=== 验证 ===")
remaining = os.listdir(GOV_DIR)
for f in remaining:
    if "治理" in f or "MOC" in f:
        print(f"  找到: {repr(f)}")
