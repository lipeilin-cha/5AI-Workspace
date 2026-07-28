# -*- coding: utf-8 -*-
"""
合同模板家族化激活脚本
1. 给所有合同注入 Frontmatter（family_links, parent_moc, contract_type, risk_level, version_status）
2. 修复孤立节点（没有 [[ ]] 的文件插入 [[ ]]）
"""
import os
import re
import sys

ROOT = r"C:\WinClaw_Vault\_approved\contract_mgmt\03_合同模板"

# 带圈数字正则
CIRCLED_RE = re.compile(r'^[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯]+')

# 业务类型映射
BUSINESS_TYPES = {
    "物资采购": "物资采购/货物采购",
    "设备采购": "设备采购",
    "设备维修": "设备维修",
    "零星工程维修": "工程维修",
    "检测技术服务": "技术服务/检测",
    "运输服务": "物流服务/运输",
    "处置服务": "环保服务/废弃物处置",
    "劳务服务": "人力资源/劳务",
    "劳务派遣": "人力资源/劳务派遣",
    "房屋土地租赁": "资产租赁/不动产",
    "车辆设备租赁": "资产租赁/设备租赁",
    "物业服务": "综合服务/物业",
    "技术服务": "技术服务",
    "保险合同": "金融服务/保险",
    "专业服务": "专业服务",
    "综合采购框架": "综合采购/框架"
}

# 风险等级
RISK_MAP = {
    "物资采购": "中", "设备采购": "高", "设备维修": "中",
    "零星工程维修": "高", "检测技术服务": "中", "运输服务": "低",
    "处置服务": "高", "劳务服务": "中", "劳务派遣": "高",
    "房屋土地租赁": "高", "车辆设备租赁": "中", "物业服务": "低",
    "技术服务": "中", "保险合同": "低", "专业服务": "中",
    "综合采购框架": "高"
}

def get_family_name(filename):
    m = CIRCLED_RE.match(filename)
    return m.group(0) if m else None

def get_version_status(filename):
    if "制式版" in filename:
        return "制式版"
    elif "示例版" in filename:
        return "示例版"
    return "制式版"

def get_contract_type(filename):
    for cn in BUSINESS_TYPES:
        if cn in filename:
            return BUSINESS_TYPES[cn]
    return "其他"

def ensure_wilink(content, filename):
    if "[[" in content:
        return content, False
    base = os.path.splitext(filename)[0]
    link = f"[[{base}]]\n"
    return link + content, True

def inject_frontmatter(filepath, filename):
    """给合同文件注入/合并 Frontmatter"""
    family_name = get_family_name(filename)
    if not family_name:
        return False  # 非合同文件

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # 确保有 [[ ]]
    content, had_wilink = ensure_wilink(content, filename)
    if had_wilink:
        print(f"  [WILINK] {filename}")

    # 提取信息
    version_status = get_version_status(filename)
    contract_type = get_contract_type(filename)
    risk_level = RISK_MAP.get(contract_type.split("/")[0], "中")
    is_attachment = "附件" in filename or "使用说明" in filename

    # 构建 family_links
    # 同目录下所有文件都是这个家族的成员
    dir_path = os.path.dirname(filepath)
    all_files = sorted([f for f in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, f))])
    family_links = []
    for af in all_files:
        if af != filename and get_family_name(af) == family_name:
            family_links.append(f"[[{os.path.splitext(af)[0]}]]")
    family_links_str = "\n".join(family_links)

    # 构建 parent_moc
    parent_moc = "[[合同管理业务门户MOC-v1.0]]"

    new_entry = f"""family_links:
{family_links_str}
parent_moc: {parent_moc}
contract_type: {contract_type}
risk_level: {risk_level}
version_status: {version_status}
"""

    # 合并 Frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            existing = parts[1].rstrip()
            has_family = "family_links:" in existing
            has_parent = "parent_moc:" in existing
            has_type = "contract_type:" in existing
            has_risk = "risk_level:" in existing
            has_status = "version_status:" in existing

            new_fm = existing
            if not has_family:
                new_fm += "\nfamily_links:\n" + family_links_str
            if not has_parent:
                new_fm += f"\nparent_moc: {parent_moc}"
            if not has_type:
                new_fm += f"\ncontract_type: {contract_type}"
            if not has_risk:
                new_fm += f"\nrisk_level: {risk_level}"
            if not has_status:
                new_fm += f"\nversion_status: {version_status}"
            new_content = "---\n" + new_fm + "\n---\n" + parts[2]
        else:
            new_content = "---\n" + new_entry + "---\n" + content
    else:
        new_content = "---\n" + new_entry + "---\n" + content

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)

    return True


def create_nav_page():
    """生成导航页"""
    nav_lines = []
    nav_lines.append("# 📝 合同编制工作台 (03_合同模板)")
    nav_lines.append("")
    nav_lines.append("💡 **使用指南**：本目录下的所有合同均已完成标准化改造。编制合同时，请直接复制**制式版**进行修改。")
    nav_lines.append("")
    nav_lines.append("📂 **按业务类型快速索引**")
    nav_lines.append("")

    # 按顺序列出
    ordered = [
        ("①物资采购合同", "物资采购/货物采购"),
        ("②设备采购合同", "设备采购"),
        ("③设备维修合同", "设备维修"),
        ("④零星工程维修合同", "工程维修"),
        ("⑤检测技术服务合同", "技术服务/检测"),
        ("⑥运输服务合同", "物流服务/运输"),
        ("⑦处置服务合同", "环保服务/废弃物处置"),
        ("⑧劳务服务合同", "人力资源/劳务"),
        ("⑨劳务派遣合同", "人力资源/劳务派遣"),
        ("⑩房屋土地租赁合同", "资产租赁/不动产"),
        ("⑪车辆设备租赁合同", "资产租赁/设备租赁"),
        ("⑫物业服务合同", "综合服务/物业"),
        ("⑬技术服务合同", "技术服务"),
        ("⑭保险合同", "金融服务/保险"),
        ("⑮专业服务合同", "专业服务"),
        ("⑯综合采购框架合同", "综合采购/框架"),
    ]

    for name, ctype in ordered:
        nav_lines.append(f"• [[{name}|{ctype}]]")
    nav_lines.append("")

    nav_lines.append("🛠️ **编制原则**")
    nav_lines.append("")
    nav_lines.append("1. **严禁套用示例版**：示例版仅作格式参考，正式签署必须使用**制式版**。")
    nav_lines.append("2. **附件完整性**：编制时必须检查 `family_links` 中列出的所有附件是否已一并填写。")
    nav_lines.append("")

    nav_content = "\n".join(nav_lines)
    nav_path = os.path.join(ROOT, "00_合同编制工作台.md")
    with open(nav_path, "w", encoding="utf-8") as f:
        f.write(nav_content)
    return nav_path


def main():
    print("=" * 50)
    print("🚀 合同模板家族化激活")
    print("=" * 50)

    files_processed = 0
    files_updated = 0

    # 遍历所有合同文件夹
    for dir_name in sorted(os.listdir(ROOT)):
        dir_path = os.path.join(ROOT, dir_name)
        if not os.path.isdir(dir_path):
            continue

        for filename in sorted(os.listdir(dir_path)):
            file_path = os.path.join(dir_path, filename)
            if not os.path.isfile(file_path):
                continue
            if filename == "00_合同编制工作台.md":
                continue

            files_processed += 1
            result = inject_frontmatter(file_path, filename)
            if result:
                files_updated += 1

    print(f"\n[OK] 处理 {files_processed} 个文件，注入/更新 {files_updated} 个文件的 Frontmatter")

    # 生成导航页
    nav_path = create_nav_page()
    print(f"[OK] 已创建导航页: {nav_path}")

    print("\n下一步：")
    print('  cd C:\\WinClaw_Vault && git add -A')
    print('  git commit -m "feat: 激活合同模板库，建立编制导航与家族链接"')


if __name__ == "__main__":
    main()
