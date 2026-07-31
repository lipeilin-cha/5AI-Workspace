# -*- coding: utf-8 -*-
"""Fix relates/family_links references in template files"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\WinClaw_Vault\_approved\contract_mgmt\03_合同模板"

# Build mapping: ①→01- ②→02- ... ⑯→16-
circle_to_num = {}
for i in range(16):
    circle = chr(0x2460 + i)
    num = f"{i+1:02d}-"
    circle_to_num[circle] = num

fixed = 0
errors = []
for root, dirs, files in os.walk(BASE):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        path = os.path.join(root, fname)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            original = content
            for circle, num in circle_to_num.items():
                content = content.replace(circle, num)
            if content != original:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                fixed += 1
                rel = os.path.relpath(path, BASE)
                try:
                    print(f"  {rel}")
                except:
                    print(f"  [file in {os.path.dirname(rel)}]")
        except Exception as e:
            errors.append(f"{path}: {e}")

print(f"\nFixed: {fixed} files")
for e in errors:
    print(f"ERROR: {e}")
