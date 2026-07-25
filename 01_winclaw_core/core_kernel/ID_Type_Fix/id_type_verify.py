#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
id_type_verify.py
WinClaw v1.3 — ID-Type 一致性验证脚本

扫描 _approved/ 下所有 .md 文件，检查：
  1. M1 五字段是否齐全（id, type, version, effective_date, trust_level）
  2. id 前缀是否与 type 一致
  3. 输出合规率和详细报告
"""

import os
import datetime

APPROVED = r"C:\WinClaw_Vault\_approved"
REPORT = r"C:\WinClaw_Vault\_metrics\reports\id_type_verify_"

TYPE_TO_PREFIX = {
    "rule": "rule", "entity": "entity", "reg": "reg",
    "sop": "sop", "case": "case", "template": "template",
    "doc": "doc"
}

def read_frontmatter(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read(5000)
    except:
        try:
            with open(filepath, "r", encoding="gbk") as f:
                content = f.read(5000)
        except:
            return None, "READ_ERROR"

    if not content.startswith("---"):
        return None, "NO_FRONTMATTER"

    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, "INVALID_FRONTMATTER"

    fm_text = parts[1]
    info = {}
    for line in fm_text.strip().split("\n"):
        line = line.strip()
        if ":" in line and not line.startswith("#"):
            key, _, val = line.partition(":")
            info[key.strip()] = val.strip().strip('"').strip("'")

    return info, "OK"

def get_id_prefix(id_value):
    if not id_value:
        return None
    parts = id_value.split("-")
    return parts[0].lower() if parts else None

def main():
    if not os.path.exists(APPROVED):
        print(f"❌ 目录不存在: {APPROVED}")
        return

    all_files = []
    for root, dirs, files in os.walk(APPROVED):
        for f in files:
            if f.endswith(".md"):
                all_files.append(os.path.join(root, f))

    total = len(all_files)
    print(f"📊 扫描到 {total} 个 .md 文件\n")

    m1_complete = 0
    type_consistent = 0
    trust_level_ok = 0
    version_ok = 0
    id_ok = 0
    effective_date_ok = 0

    issues = {
        "no_frontmatter": [],
        "missing_m1": [],
        "type_id_mismatch": [],
        "invalid_trust_level": []
    }

    for fp in sorted(all_files):
        rel_path = os.path.relpath(fp, APPROVED)
        info, status = read_frontmatter(fp)

        if status != "OK" or not info:
            issues["no_frontmatter"].append(rel_path)
            continue

        # M1 五字段检查
        has_id = bool(info.get("id"))
        has_type = bool(info.get("type"))
        has_version = bool(info.get("version"))
        has_effective = bool(info.get("effective_date"))
        has_trust = bool(info.get("trust_level"))

        m1_fields = [has_id, has_type, has_version, has_effective, has_trust]
        m1_count = sum(m1_fields)

        if m1_count == 5:
            m1_complete += 1
        else:
            missing = []
            if not has_id: missing.append("id")
            if not has_type: missing.append("type")
            if not has_version: missing.append("version")
            if not has_effective: missing.append("effective_date")
            if not has_trust: missing.append("trust_level")
            issues["missing_m1"].append((rel_path, missing))

        if has_id: id_ok += 1
        if has_version: version_ok += 1
        if has_effective: effective_date_ok += 1

        # trust_level 检查
        tl = info.get("trust_level", "").upper()
        if tl in ["L0", "L1", "L2"]:
            trust_level_ok += 1
        else:
            issues["invalid_trust_level"].append((rel_path, tl))

        # ID-Type 一致性检查
        if has_id and has_type:
            id_prefix = get_id_prefix(info["id"])
            expected = TYPE_TO_PREFIX.get(info["type"].lower())
            if id_prefix and expected and id_prefix == expected:
                type_consistent += 1
            else:
                issues["type_id_mismatch"].append((
                    rel_path,
                    f"id前缀={id_prefix}, type={info['type']}, 期望前缀={expected}"
                ))

    # 输出报告
    report_path = REPORT + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".md"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)

    lines = []
    lines.append("# ID-Type 一致性验证报告\n")
    lines.append(f"**生成时间**: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append(f"**扫描目录**: `_approved/`\n")
    lines.append(f"**总文件数**: {total}\n\n")

    lines.append("## 核心指标\n\n")
    lines.append("| 指标 | 通过数 | 总数 | 通过率 |\n")
    lines.append("|------|--------|------|--------|\n")
    lines.append(f"| M1 五字段完整 | {m1_complete} | {total} | {m1_complete/total*100:.1f}% |\n")
    lines.append(f"| trust_level 合法 | {trust_level_ok} | {total} | {trust_level_ok/total*100:.1f}% |\n")
    lines.append(f"| ID-Type 一致 | {type_consistent} | {total} | {type_consistent/total*100:.1f}% |\n")
    lines.append(f"| id 存在 | {id_ok} | {total} | {id_ok/total*100:.1f}% |\n")
    lines.append(f"| version 存在 | {version_ok} | {total} | {version_ok/total*100:.1f}% |\n")
    lines.append(f"| effective_date 存在 | {effective_date_ok} | {total} | {effective_date_ok/total*100:.1f}% |\n\n")

    # 详细问题
    if issues["no_frontmatter"]:
        lines.append(f"## ❌ 无 Frontmatter ({len(issues['no_frontmatter'])} 个)\n\n")
        for p in issues["no_frontmatter"][:50]:
            lines.append(f"- `{p}`\n")
        lines.append("\n")

    if issues["missing_m1"]:
        lines.append(f"## 🟡 M1 字段缺失 ({len(issues['missing_m1'])} 个)\n\n")
        lines.append("| 文件 | 缺失字段 |\n")
        lines.append("|------|----------|\n")
        for p, m in issues["missing_m1"][:100]:
            lines.append(f"| `{p}` | {', '.join(m)} |\n")
        lines.append("\n")

    if issues["type_id_mismatch"]:
        lines.append(f"## ⚠️ ID-Type 不一致 ({len(issues['type_id_mismatch'])} 个)\n\n")
        lines.append("| 文件 | 问题描述 |\n")
        lines.append("|------|----------|\n")
        for p, desc in issues["type_id_mismatch"][:100]:
            lines.append(f"| `{p}` | {desc} |\n")
        lines.append("\n")

    if issues["invalid_trust_level"]:
        lines.append(f"## 🔴 trust_level 非法 ({len(issues['invalid_trust_level'])} 个)\n\n")
        for p, tl in issues["invalid_trust_level"][:50]:
            lines.append(f"- `{p}`: `{tl}`\n")
        lines.append("\n")

    # 最终结论
    overall = (m1_complete / total) * 0.4 + (type_consistent / total) * 0.4 + (trust_level_ok / total) * 0.2
    lines.append(f"## 🏆 总体合规率\n\n")
    lines.append(f"**加权合规率: {overall*100:.1f}%**\n\n")

    if overall >= 0.999:
        lines.append("🎉 **恭喜！全部文件 M1 合规 + ID-Type 一致！**\n")
    elif overall >= 0.95:
        lines.append("🟢 系统健康，遗留问题可在宽限期内修复。\n")
    elif overall >= 0.80:
        lines.append("🟡 系统亚健康，建议尽快修复不一致项。\n")
    else:
        lines.append("🔴 系统不健康，需立即处理。\n")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # 控制台输出
    print(f"{'=' * 50}")
    print(f"📊 验证结果")
    print(f"{'=' * 50}")
    print(f"   M1 五字段完整:   {m1_complete}/{total} ({m1_complete/total*100:.1f}%)")
    print(f"   trust_level 合法: {trust_level_ok}/{total} ({trust_level_ok/total*100:.1f}%)")
    print(f"   ID-Type 一致:    {type_consistent}/{total} ({type_consistent/total*100:.1f}%)")
    print(f"\n🏆 加权合规率: {overall*100:.1f}%")

    if overall >= 0.999:
        print(f"🎉 恭喜！全部文件 M1 合规 + ID-Type 一致！")
    elif overall >= 0.95:
        print(f"🟢 系统健康")
    else:
        print(f"⚠️ 仍需修复")

    print(f"\n📄 报告已保存: {report_path}")

if __name__ == "__main__":
    main()
