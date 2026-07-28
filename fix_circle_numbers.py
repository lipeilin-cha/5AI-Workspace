# -*- coding: utf-8 -*-
"""
全量重命名：带圈数字 -> 两位数编号
纯 ASCII Python 脚本，通过 Unicode 码位动态构建映射
"""
import os
import sys

BASE = r"C:\WinClaw_Vault"
APPROVED = os.path.join(BASE, "_approved")

# 通过 Unicode 码位动态构建映射，不硬编码任何带圈数字
# ①=U+2460, ②=U+2461 ... ⑳=U+2473
# ①->01, ②->02 ... ⑩->10, ⑪->11 ... ⑳->20
CIRCLE_MAP = {}
for i in range(20):
    circle = chr(0x2460 + i)  # ① 到 ⑳
    num = f"{i+1:02d}-"       # 01- 到 20-
    CIRCLE_MAP[circle] = num

def replace_circle_in_file(filepath):
    """替换文件中所有带圈数字引用为两位数"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return False
    
    original = content
    for circle, num in CIRCLE_MAP.items():
        content = content.replace(circle, num)
    
    if content != original:
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception:
            return False
    return False

def main():
    changed_files = []
    renamed_folders = []
    
    # Step 1: 重命名合同模板文件夹（通过 PowerShell 执行）
    template_dir = os.path.join(APPROVED, 'contract_mgmt', '03_合同模板')
    if os.path.exists(template_dir):
        entries = os.scandir(template_dir)
        for entry in entries:
            if entry.is_dir():
                for circle, num in CIRCLE_MAP.items():
                    if circle in entry.name:
                        new_name = entry.name.replace(circle, num)
                        old_path = entry.path
                        new_path = os.path.join(template_dir, new_name)
                        if not os.path.exists(new_path):
                            renamed_folders.append((entry.name, new_name, old_path, new_path))
                        break
    
    # Step 2: 替换所有 .md 文件内容
    for domain in ['contract_mgmt', 'procurement', 'bidding', 'finance']:
        d = os.path.join(APPROVED, domain)
        if os.path.exists(d):
            for root, dirs, files in os.walk(d):
                for fname in files:
                    if fname.endswith('.md'):
                        fpath = os.path.join(root, fname)
                        if replace_circle_in_file(fpath):
                            changed_files.append(fpath)
    
    # Step 3: 处理 _governance
    gov = os.path.join(BASE, '_governance')
    if os.path.exists(gov):
        for root, dirs, files in os.walk(gov):
            for fname in files:
                if fname.endswith('.md'):
                    fpath = os.path.join(root, fname)
                    if replace_circle_in_file(fpath):
                        changed_files.append(fpath)
    
    # Step 4: 输出 PowerShell 命令供调用
    print(f"RENAMED_FOLDERS={len(renamed_folders)}")
    print(f"MODIFIED_FILES={len(changed_files)}")
    
    for old, new, old_path, new_path in renamed_folders:
        # 输出为 PowerShell 命令
        print(f"RENAMING|{old_path}|{new_path}")

if __name__ == '__main__':
    main()
