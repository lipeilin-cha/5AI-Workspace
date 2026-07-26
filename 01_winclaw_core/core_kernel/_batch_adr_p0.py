"""
P0 ADR Batch Resolver: Add version + relates + clear conflict flag
for all 16 制式版 contract templates + 编制工作手册.
"""
import os, re

BASE = r"C:\WinClaw_Vault\_approved\contract_mgmt\03_合同模板"

# Mapping: contract_dir → main_filename (制式版), example_filename (示例版)
# The '?' prefix contracts are inside subdirs named the same
CONTRACTS = [
    ("①物资采购合同",     "①物资采购合同（制式版）.md",      "①物资采购合同（示例版）.md"),
    ("②设备采购合同",     "②设备采购合同（制式版）.md",      "②设备采购合同（示例版）.md"),
    ("③设备维修合同",     "③设备维修合同（制式版）.md",      "③设备维修合同（示例版）.md"),
    ("④零星工程维修合同", "④零星工程维修合同（制式版）.md",  "④零星工程维修合同（示例版）.md"),
    ("⑤检测技术服务合同", "⑤检测技术服务合同（制式版）.md",  "⑤检测技术服务合同（示例版）.md"),
    ("⑥运输服务合同",     "⑥运输服务合同（制式版）.md",      "⑥运输服务合同（示例版）.md"),
    ("⑦处置服务合同",     "⑦处置服务合同（制式版）.md",      "⑦处置服务合同（示例版）.md"),
    ("⑧劳务服务合同",     "⑧劳务服务合同（制式版）.md",      "⑧劳务服务合同（示例版）.md"),
    ("⑨劳务派遣合同",     "⑨劳务派遣合同（制式版）.md",      "⑨劳务派遣合同（示例版）.md"),
    ("⑩房屋土地租赁合同", "⑩房屋土地租赁合同（制式版）.md",  "⑩房屋土地租赁合同（示例版）.md"),
    ("\u246a车辆设备租赁合同", "\u246a车辆设备租赁合同（制式版）.md",  "\u246a车辆设备租赁合同（示例版）.md"),
    ("\u246b物业服务合同",     "\u246b物业服务合同（制式版）.md",      "\u246b物业服务合同（示例版）.md"),
    ("\u246c技术服务合同",     "\u246c技术服务合同（制式版）.md",      "\u246c技术服务合同（示例版）.md"),
    ("\u246d保险合同",         "\u246d保险合同（制式版）.md",          "\u246d保险合同（示例版）.md"),
    ("\u246e专业服务合同",     "\u246e专业服务合同（制式版）.md",      "\u246e专业服务合同（示例版）.md"),
    ("\u246f综合采购框架合同", "\u246f综合采购框架合同（制式版）.md",  "\u246f综合采购框架合同（示例版）.md"),
]

def process_file(filepath, relates_value):
    """Update frontmatter: version 1.0→5.0, add relates, clear conflict flag."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check frontmatter exists
    if not content.startswith('---'):
        print(f"  ⚠️  No frontmatter: {filepath}")
        return False
    
    # Find second ---
    second = content.find('---', 3)
    if second == -1:
        print(f"  ⚠️  No closing ---: {filepath}")
        return False
    
    frontmatter = content[3:second].strip()
    body = content[second+3:]
    
    lines = frontmatter.split('\n')
    new_lines = []
    has_conflict = False
    
    for line in lines:
        stripped = line.strip()
        # Update version
        if stripped.startswith('version:'):
            new_lines.append('version: 5.0')
        # Track conflict flag
        elif stripped.startswith('has_structural_conflict:'):
            has_conflict = True
            new_lines.append('has_structural_conflict: false')
        # Skip relates if already exists
        elif stripped.startswith('relates:'):
            new_lines.append(line)  # keep existing
        else:
            new_lines.append(line)
    
    # Add relates after trust_level if not present
    has_relates = any(l.strip().startswith('relates:') for l in new_lines)
    if not has_relates:
        # Insert after trust_level line
        insert_after = -1
        for i, line in enumerate(new_lines):
            if line.strip().startswith('trust_level:'):
                insert_after = i
                break
        if insert_after >= 0:
            new_lines.insert(insert_after + 1, f'relates: [{relates_value}]')
        else:
            new_lines.append(f'relates: [{relates_value}]')
    
    # Add has_structural_conflict if wasn't present
    if not has_conflict:
        new_lines.append('has_structural_conflict: false')
    
    new_frontmatter = '\n'.join(new_lines)
    new_content = f'---\n{new_frontmatter}\n---{body}'
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"  ✅ Updated: {os.path.basename(filepath)}")
    return True

# Process 16 制式版 contracts
success = 0
for contract_dir, main_file, example_file in CONTRACTS:
    # Determine subdirectory structure
    # For ①-⑩, files are directly in 制式版 subfolder
    # For ? contracts, same structure
    subdir = os.path.join(BASE, contract_dir, '制式版')
    filepath = os.path.join(subdir, main_file)
    
    if not os.path.exists(filepath):
        print(f"❌ NOT FOUND: {filepath}")
        continue
    
    # The relates value points to the example version
    example_relpath = f"{contract_dir}/示例版/{example_file}"
    relates_value = example_relpath
    
    print(f"\n📄 {contract_dir}:")
    if process_file(filepath, relates_value):
        success += 1

# Also fix ADR-050 (C02_审核意见标准模板) and ADR-026 (C03_常见合同风险条款库)
# These have has_structural_conflict: true but are single-file (no real conflict pair)
print(f"\n📄 C02_审核意见标准模板:")
process_file(os.path.join(BASE, '..', '04_模板', 'C02_审核意见标准模板.md'), 'contract-review-template')
success += 1
print(f"\n📄 C03_常见合同风险条款库:")
process_file(os.path.join(BASE, '..', '04_模板', 'C03_常见合同风险条款库.md'), 'contract-risk-clause-library')
success += 1

# Process 制式合同编制工作手册.md (root of 03_合同模板)
print(f"\n📄 制式合同编制工作手册:")
handbook = os.path.join(BASE, '制式合同编制工作手册.md')
if os.path.exists(handbook):
    if process_file(handbook, '制式合同编制工作手册-v5.0'):
        success += 1
else:
    print(f"  ❌ NOT FOUND")

print(f"\n{'='*40}")
print(f"Total processed: {success}/17 files")
