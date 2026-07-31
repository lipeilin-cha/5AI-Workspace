#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
knowledge_health_check.py - 知识库健康检查（完善版）

功能：
1. 扫描 _approved/ 下所有知识文件
2. 检查 Frontmatter 完整性
3. 检查链接有效性
4. 检查 ID 命名规范
5. 检查信任染色一致性
6. 生成健康报告

用法：
    python knowledge_health_check.py                    # 执行完整检查
    python knowledge_health_check.py --quick            # 快速检查
    python knowledge_health_check.py --output json      # 输出JSON格式
    python knowledge_health_check.py --fix              # 自动修复部分问题

路径：
    报告: C:/WinClaw_Vault/logs/knowledge_health_*.json
"""

import os
import sys
import json
import re
import time
import hashlib
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter

# ========== 配置 ==========
WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED_DIR = os.path.join(WINCLAW_HOME, "_approved")
LOGS_DIR = os.path.join(WINCLAW_HOME, "logs")
REPORT_PATH = os.path.join(LOGS_DIR, f"knowledge_health_{datetime.now().strftime('%Y%m%d')}.json")

# 域定义
STRICT_DOMAINS = {"contract_mgmt", "procurement", "bidding", "finance"}
VALID_TYPES = {"rule", "contract", "case", "reference", "template", "index", "adr", "faq", "soul", "agent", "document", "concept", "placeholder", "synthesis"}
VALID_STATUS = {"active", "draft", "deprecated", "archived", "pending"}
VALID_TRUST = {"L0", "L1", "L2"}

TYPE_ALIASES = {
    "reg": "rule", "规则": "rule",
    "doc": "document", "文档": "document",
    "tpl": "template", "模板": "template",
    "sop": "sop", "流程": "sop",
    "case": "case", "案例": "case",
    "entity": "entity", "实体": "entity"
}

# ============================================================
# 工具函数
# ============================================================

def read_file_text(filepath):
    """读取文件内容（自动检测编码）"""
    try:
        with open(filepath, "rb") as f:
            raw = f.read()
        if raw.startswith(b"\xef\xbb\xbf"):
            return raw[3:].decode("utf-8-sig"), "utf-8-sig"
        try:
            return raw.decode("utf-8"), "utf-8"
        except UnicodeDecodeError:
            return raw.decode("gbk", errors="ignore"), "gbk"
    except Exception as e:
        return None, str(e)


def extract_frontmatter(content):
    """提取 Frontmatter"""
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not match:
        return None
    try:
        import yaml
        return yaml.safe_load(match.group(1))
    except:
        # 手动解析简单情况
        result = {}
        for line in match.group(1).split("\n"):
            if ":" in line and not line.strip().startswith("#"):
                key, val = line.split(":", 1)
                result[key.strip()] = val.strip().strip('"').strip("'")
        return result


def normalize_id(id_str):
    """标准化 ID"""
    if not id_str:
        return ""
    return id_str.lower().strip()


def normalize_type(type_str):
    """标准化类型"""
    if not type_str:
        return "unknown"
    return TYPE_ALIASES.get(type_str.lower(), type_str.lower())


def get_file_hash(filepath):
    """计算文件 MD5"""
    try:
        with open(filepath, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
    except:
        return None


# ============================================================
# 核心检查函数
# ============================================================

def scan_files():
    """扫描所有 .md 文件"""
    files = []
    for root, dirs, filenames in os.walk(APPROVED_DIR):
        for f in filenames:
            if f.endswith(".md"):
                rel_path = os.path.relpath(os.path.join(root, f), WINCLAW_HOME)
                files.append({
                    "path": os.path.join(root, f),
                    "rel_path": rel_path,
                    "filename": f,
                    "size": os.path.getsize(os.path.join(root, f))
                })
    return files


def check_frontmatter(file_info):
    """检查 Frontmatter 完整性"""
    content, _ = read_file_text(file_info["path"])
    if not content:
        return {"has_frontmatter": False, "error": "读取失败"}

    fm = extract_frontmatter(content)
    if not fm:
        return {"has_frontmatter": False, "error": "无 Frontmatter"}

    # 检查 M1 字段
    m1_fields = ["id", "type", "title", "domain", "version", "status", "created"]
    m1_present = [f for f in m1_fields if f in fm]
    m1_missing = [f for f in m1_fields if f not in fm]

    # 检查 M2 字段
    m2_fields = ["tags", "relates", "trust_level", "reviewer", "review_date"]
    m2_present = [f for f in m2_fields if f in fm]

    # 检查 M3 字段
    m3_fields = ["evolution", "overrides", "deprecated_reason"]
    m3_present = [f for f in m3_fields if f in fm]

    # 验证字段值
    validation = {}
    if "type" in fm:
        val = normalize_type(fm["type"])
        validation["type_valid"] = val in VALID_TYPES or val == "unknown"
        validation["type_normalized"] = val

    if "status" in fm:
        validation["status_valid"] = fm["status"] in VALID_STATUS

    if "trust_level" in fm:
        validation["trust_valid"] = fm["trust_level"] in VALID_TRUST

    if "id" in fm:
        validation["id_format"] = bool(re.match(r'^[a-z0-9_-]{3,64}$', fm["id"].lower()))

    if "domain" in fm:
        validation["domain_valid"] = fm["domain"] in STRICT_DOMAINS

    return {
        "has_frontmatter": True,
        "m1_present": m1_present,
        "m1_missing": m1_missing,
        "m2_present": m2_present,
        "m3_present": m3_present,
        "validation": validation,
        "frontmatter": fm
    }


def check_links(content, filepath):
    """检查链接有效性"""
    if not content:
        return {"total": 0, "valid": 0, "broken": 0, "broken_links": []}

    # 匹配 WikiLink [[...]]
    pattern = r'\[\[([^\]]+)\]\]'
    links = re.findall(pattern, content)

    valid = []
    broken = []
    for link in links:
        # 检查是否是目录链接
        is_dir = link.endswith("/") or "/" in link and not link.endswith(".md")
        if is_dir:
            # 检查是否有对应的 MOC
            moc_pattern = link.rstrip("/") + "-MOC"
            if f"[[{moc_pattern}]]" in content:
                valid.append(link)
            else:
                broken.append(link)
            continue

        # 检查链接目标是否存在（支持 [[target|display]] 管道格式）
        target = link.split("|")[0]
        target = target.split("/")[-1] if "/" in target else target
        target_clean = target.replace(".md", "")

        # 查找对应文件
        found = False
        for root, dirs, files in os.walk(APPROVED_DIR):
            for f in files:
                if f.endswith(".md"):
                    name = f.replace(".md", "")
                    if name == target_clean or name == link:
                        found = True
                        break
            if found:
                break

        if found:
            valid.append(link)
        else:
            broken.append(link)

    return {
        "total": len(links),
        "valid": len(valid),
        "broken": len(broken),
        "broken_links": broken[:20]  # 限制数量
    }


def check_id_naming(file_info):
    """检查 ID 命名规范"""
    content, _ = read_file_text(file_info["path"])
    if not content:
        return {"valid": False, "reason": "无法读取"}

    fm = extract_frontmatter(content)
    if not fm:
        return {"valid": False, "reason": "无 Frontmatter"}

    id_val = fm.get("id", "")
    if not id_val:
        return {"valid": False, "reason": "ID 为空"}

    # 检查格式: [type]-[domain]-[name]-[YYYYMMDD]
    pattern = r'^[a-z0-9_-]+-[a-z0-9_-]+-[a-z0-9_-]+-\d{8}$'
    is_valid = bool(re.match(pattern, id_val.lower()))

    return {
        "valid": is_valid,
        "id": id_val,
        "format": pattern if is_valid else "不符合"
    }


def check_trust_consistency(file_info):
    """检查信任染色一致性"""
    content, _ = read_file_text(file_info["path"])
    if not content:
        return {"consistent": False, "reason": "无法读取"}

    fm = extract_frontmatter(content)
    if not fm:
        return {"consistent": False, "reason": "无 Frontmatter"}

    trust = fm.get("trust_level", "L0")
    status = fm.get("status", "draft")

    # 规则: active 应为 L1, archived 应为 L2, draft/pending 可为 L0
    expected = {
        "active": "L1",
        "archived": "L2",
        "deprecated": "L2",
        "draft": "L0",
        "pending": "L0"
    }

    expected_trust = expected.get(status, "L0")
    consistent = trust == expected_trust

    return {
        "consistent": consistent,
        "trust_level": trust,
        "status": status,
        "expected": expected_trust
    }


# ============================================================
# 主函数
# ============================================================

def main():
    import argparse
    parser = argparse.ArgumentParser(description="知识库健康检查")
    parser.add_argument("--quick", action="store_true", help="快速检查")
    parser.add_argument("--output", choices=["json", "md"], default="json", help="输出格式")
    parser.add_argument("--fix", action="store_true", help="自动修复部分问题")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  知识库健康检查")
    print("=" * 60)

    # 扫描文件
    files = scan_files()
    print(f"\n[INFO] 扫描到 {len(files)} 个文件")

    # 检查每个文件
    results = []
    errors = {
        "no_frontmatter": [],
        "invalid_type": [],
        "invalid_status": [],
        "invalid_trust": [],
        "invalid_id": [],
        "broken_links": [],
        "domain_mismatch": []
    }

    link_stats = {"total": 0, "valid": 0, "broken": 0}

    for f in files:
        # Frontmatter 检查
        fm_result = check_frontmatter(f)
        if not fm_result["has_frontmatter"]:
            errors["no_frontmatter"].append(f["rel_path"])
            continue

        fm = fm_result["frontmatter"]
        validation = fm_result.get("validation", {})

        # 类型验证
        f_type = fm.get("type", "unknown")
        if f_type not in VALID_TYPES:
            errors["invalid_type"].append(f"{f['rel_path']}: {f_type}")

        # 状态验证
        f_status = fm.get("status", "unknown")
        if f_status not in VALID_STATUS:
            errors["invalid_status"].append(f"{f['rel_path']}: {f_status}")

        # 信任验证
        f_trust = fm.get("trust_level", "L0")
        if f_trust not in VALID_TRUST:
            errors["invalid_trust"].append(f"{f['rel_path']}: {f_trust}")

        # ID 验证
        id_result = check_id_naming(f)
        if not id_result.get("valid", False):
            errors["invalid_id"].append(f"{f['rel_path']}: {id_result.get('id', '无ID')}")

        # 域匹配
        domain = fm.get("domain", "")
        if domain and domain not in STRICT_DOMAINS and domain not in ["general", "cross-domain"]:
            errors["domain_mismatch"].append(f"{f['rel_path']}: {domain}")

        # 链接检查
        content, _ = read_file_text(f["path"])
        link_result = check_links(content or "", f["path"])
        link_stats["total"] += link_result["total"]
        link_stats["valid"] += link_result["valid"]
        link_stats["broken"] += link_result["broken"]
        if link_result["broken_links"]:
            errors["broken_links"].extend([f"{f['rel_path']}: {l}" for l in link_result["broken_links"][:5]])

        # 信任一致性
        trust_result = check_trust_consistency(f)
        if not trust_result["consistent"]:
            # 记录但不计入错误
            pass
        results.append({
            "file": f["rel_path"],
            "frontmatter": fm_result,
            "id_valid": id_result.get("valid", False),
            "trust_consistent": trust_result["consistent"],
            "link_health": link_result
        })

    # 统计
    print(f"\n[统计]")
    print(f"  总文件数: {len(files)}")
    print(f"  有效 Frontmatter: {len(files) - len(errors['no_frontmatter'])}")
    print(f"  无效类型: {len(errors['invalid_type'])}")
    print(f"  无效状态: {len(errors['invalid_status'])}")
    print(f"  无效信任: {len(errors['invalid_trust'])}")
    print(f"  无效 ID: {len(errors['invalid_id'])}")
    print(f"  域不匹配: {len(errors['domain_mismatch'])}")
    print(f"  链接总数: {link_stats['total']}")
    print(f"  有效链接: {link_stats['valid']}")
    print(f"  断链: {link_stats['broken']}")

    if link_stats["total"] > 0:
        link_rate = link_stats["valid"] / link_stats["total"] * 100
        print(f"  链接有效率: {link_rate:.1f}%")

    # 输出错误摘要
    print("\n[错误摘要]")
    for key, items in errors.items():
        if items:
            print(f"  {key}: {len(items)} 项")
            for item in items[:3]:
                print(f"    - {item}")
            if len(items) > 3:
                print(f"    ... 还有 {len(items)-3} 项")

    # 保存报告
    report = {
        "timestamp": datetime.now().isoformat(),
        "total_files": len(files),
        "stats": {
            "valid_frontmatter": len(files) - len(errors["no_frontmatter"]),
            "invalid_type": len(errors["invalid_type"]),
            "invalid_status": len(errors["invalid_status"]),
            "invalid_trust": len(errors["invalid_trust"]),
            "invalid_id": len(errors["invalid_id"]),
            "domain_mismatch": len(errors["domain_mismatch"]),
            "total_links": link_stats["total"],
            "valid_links": link_stats["valid"],
            "broken_links": link_stats["broken"]
        },
        "errors": errors,
        "details": results
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\n[OK] 报告已保存: {REPORT_PATH}")

    # 如果有断链，给出建议
    if link_stats["broken"] > 0:
        print(f"\n[建议] 发现 {link_stats['broken']} 条断链，请运行 link_validator_v2.py 修复")


def check_tombstone_pruning_mutex():
    """检查修剪 vs 墓碑互斥：确保同一文件不会同时被标记为"墓碑"和"待修剪"""
    approved_dir = os.path.join(WINCLAW_HOME, "_approved")
    staging_dir = os.path.join(WINCLAW_HOME, "_staging")
    conflicts = []
    total = 0

    for search_dir, label in [(approved_dir, "_approved"), (staging_dir, "_staging")]:
        if not os.path.exists(search_dir):
            continue
        for root, dirs, files in os.walk(search_dir):
            for f in files:
                if not f.endswith(".md"):
                    continue
                path = os.path.join(root, f)
                total += 1
                try:
                    with open(path, "r", encoding="utf-8") as fh:
                        content = fh.read(2000)
                    has_tombstone = "墓碑" in content or "tombstone" in content.lower()
                    has_pruning = "修剪" in content or "pruning" in content.lower() or "待修剪" in content
                    if has_tombstone and has_pruning:
                        rel = os.path.relpath(path, WINCLAW_HOME)
                        conflicts.append(rel)
                except:
                    pass

    status = "OK" if len(conflicts) == 0 else "CONFLICTS"
    print(f"\n[互斥检查] 修剪 vs 墓碑")
    print(f"  扫描文件数: {total}")
    print(f"  冲突文件数: {len(conflicts)}")
    if conflicts:
        print(f"  冲突文件:")
        for c in conflicts[:20]:
            print(f"    - {c}")
    else:
        print(f"  状态: ✅ 无互斥冲突")
    return {"status": status, "total": total, "conflicts": len(conflicts), "samples": conflicts[:20]}


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check-mutex":
        check_tombstone_pruning_mutex()
    else:
        main()
