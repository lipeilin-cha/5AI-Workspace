# -*- coding: utf-8 -*-
# Step 1: Fix the botched names (22d-, 32d- etc back to 02-, 03- etc)
# Step 2: Then rename remaining folders with circle numbers using PowerShell Move-Item

import os
import subprocess

BASE = r"C:\WinClaw_Vault"
template_dir = os.path.join(BASE, "_approved", "contract_mgmt", "03_合同模板")

# The botched names pattern: X2d- where X is the number digit(s)
# 22d- should be 02-, 32d- should be 03-, ..., 92d- should be 09-
# 102d- should be 10-, 112d- should be 11-, etc.

# First, fix the botched names using byte-level precision
# The key insight: ②(U+2461) in GBK encoding becomes "22d" in some contexts
# We need to map back precisely

fix_map = {
    "22d": "02-", "32d": "03-", "42d": "04-", "52d": "05-",
    "62d": "06-", "72d": "07-", "82d": "08-", "92d": "09-",
    "102d": "10-", "112d": "11-", "122d": "12-", "132d": "13-",
    "142d": "14-", "152d": "15-", "162d": "16-",
}

for old_prefix, new_prefix in fix_map.items():
    for entry in os.scandir(template_dir):
        if entry.is_dir() and entry.name.startswith(old_prefix):
            old_name = entry.name
            # Extract the base name after the prefix
            base_name = old_name[len(old_prefix):]
            new_name = new_prefix + base_name
            old_path = entry.path
            new_path = os.path.join(template_dir, new_name)
            if not os.path.exists(new_path):
                try:
                    os.rename(old_path, new_path)
                    print(f"Fixed: {old_name} -> {new_name}")
                except Exception as e:
                    print(f"Fix failed ({old_name}): {e}")

print("\n=== After fix ===")
for entry in sorted(os.scandir(template_dir)):
    print(f"  {entry.name}")
