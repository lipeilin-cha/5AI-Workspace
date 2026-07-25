#!/usr/bin/env python3
"""
M1 合规验证脚本（写入后自动验证）
功能：扫描 _approved 目录下所有 .md 文件，统计 M1 字段完整率
用法：python m1_verify.py
"""

import os
import re
import datetime

APPROVED = r"C:\WinClaw_Vault\_approved"

REQUIRED_FIELDS = ["id", "type", "version", "effective_date", "trust_level"]


def parse_frontmatter(content):
    if not content.startswith("---"):
        return {}
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}
    fm = {}
    for line in parts[1].strip().split("\n"):
        line = line.strip()
        if ":" in line and not line.startswith("#"):
            key, _, value = line.partition(":")
            fm[key.strip()] = value.strip()
    return fm


def main():
    total = 0
    stats = {f: 0 for f in REQUIRED_FIELDS}
    issues = []
    type_prefix_mismatch = []

    for root, dirs, files in os.walk(APPROVED):
        for f in files:
            if not f.endswith(".md"):
                continue
            fp = os.path.join(root, f)
            total += 1
            try:
                with open(fp, "r", encoding="utf-8") as fh:
                    content = fh.read(3000)
                fm = parse_frontmatter(content)

                for field in REQUIRED_FIELDS:
                    if field in fm and fm[field].strip():
                        stats[field] += 1
                    else:
                        if field == "trust_level":
                            issues.append(f"  ❌ {os.path.relpath(fp, APPROVED)}: 缺 trust_level")

                # 检查 id 前缀与 type 一致性
                if "id" in fm and "type" in fm:
                    id_val = fm["id"]
                    type_val = fm["type"]
                    expected_prefix = type_val + "-"
                    if not id_val.startswith(expected_prefix):
                        type_prefix_mismatch.append(
                            f"  ⚠️ {os.path.relpath(fp, APPROVED)}: id={id_val} 但 type={type_val}"
                        )

            except Exception as e:
                issues.append(f"  ❌ {fp}: {e}")

    # 输出报告
    print("=" * 60)
    print(f"📊 M1 合规扫描报告 - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 扫描目录: {APPROVED}")
    print(f"📄 总文件数: {total}")
    print()
    print("| 字段 | 完整数 | 缺失数 | 完整率 | 状态 |")
    print("|:--|:--:|:--:|:--:|:--:|")
    for field in REQUIRED_FIELDS:
        complete = stats[field]
        missing = total - complete
        pct = (complete / total * 100) if total > 0 else 0
        status = "✅" if pct == 100 else ("🟡" if pct >= 90 else "🔴")
        print(f"| {field} | {complete} | {missing} | {pct:.1f}% | {status} |")

    print()
    if type_prefix_mismatch:
        print(f"⚠️ ID-Type 前缀不一致 ({len(type_prefix_mismatch)} 个):")
        for m in type_prefix_mismatch[:10]:
            print(m)
        if len(type_prefix_mismatch) > 10:
            print(f"  ... 还有 {len(type_prefix_mismatch)-10} 个")

    if issues and len(issues) < 20:
        print(f"\n❌ 缺失字段详情:")
        for i in issues:
            print(i)

    # 总分
    overall = sum(stats.values()) / (total * len(REQUIRED_FIELDS)) * 100
    print()
    print(f"🏆 M1 总体合规率: {overall:.1f}%")
    if overall == 100:
        print("🎉 恭喜！全部文件 M1 合规！")
    elif overall >= 90:
        print("🟡 基本合规，建议宽限期内补齐剩余字段")
    else:
        print("🔴 不合规，需要立即处理")


if __name__ == "__main__":
    main()
