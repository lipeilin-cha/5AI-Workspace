#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
id_type_fix_proposal.py
WinClaw v1.3 — ID-Type 前缀一致性修正提案生成器

功能：扫描 _approved/ 下所有 .md 文件，找出 id 前缀与 type 不一致的文件，
      根据文件内容性质判断正确的 type，生成修正提案（只读，不修改原文件）。

判定规则（以内容性质为准）：
  - 定义/术语/KPI/指标/标准/规则/模型/引擎/矩阵/阈值/评分 → rule
  - 公司档案/供应商画像/台账/编码体系/索引/清单(非标准类) → entity
  - 法律/法规/管理办法/条例/制度/规定/手册(法律培训类) → reg
  - 流程/SOP/工作流/操作手册/逃生舱 → sop
  - 案例/教训/FAQ/经验/复盘/对策/急救 → case
  - 模板/框架/格式/结构/封面 → template
  - 报告/说明/分析/图谱/索引(知识类)/数据 → doc
"""

import os
import re
import datetime
import json

APPROVED = r"C:\WinClaw_Vault\_approved"
OUTPUT = r"C:\WinClaw_Vault\_staging\id_type_fix_proposal.md"

# ============================================================
# 内容性质判定规则（按优先级排列，从上到下匹配）
# ============================================================
CONTENT_RULES = [
    # (关键词列表, 判定为 type, 匹配逻辑)
    (["sop", "工作流", "流程", "操作手册", "逃生舱", "工作区管理"], "sop"),
    (["法律", "法规", "条例", "办法", "规定", "制度", "管理办法", "管理规定", "手册"], "reg"),
    (["案例", "教训", "faq", "经验", "复盘", "对策", "急救", "常见问题", "改善案例", "失败案例"], "case"),
    (["模板", "框架", "封面", "目录模板", "结构"], "template"),
    (["定义", "术语", "kpi", "指标", "标准", "规则", "模型", "引擎", "矩阵", "阈值", "评分", "权重", "校验", "预警", "预测", "决策", "趋势", "比价", "报价", "价格", "成本", "风险", "合规", "审查", "审核", "评估", "评价", "考核", "资质", "围标", "废标", "无效响应", "投标决策", "标书", "招标文件", "评审", "谈判", "降本", "采购方式", "金额阈值", "控制价", "非招标", "紧急采购", "直接采购", "唯一性", "参数冲突", "知识库与制度", "法规索引", "合规红线", "法规库"], "rule"),
    (["报告", "说明", "分析", "图谱", "数据", "索引", "台账", "编码", "清单", "桥接表", "moc", "knowlege", "knowledge"], "doc"),
    (["公司信息", "公司", "供应商画像", "供应商分级", "供应商能力", "供应商档案", "供应商风险", "供应商推荐", "联合体", "国产替代", "原材料价格", "招标信息源", "历史采购", "历史投标", "历史中标", "数据源", "数据字典", "报表模板", "资质证书", "竞争对手", "商机", "能力矩阵", "需求表", "整改跟踪", "用户偏好", "行业对标", "现金流", "异常案例", "需求审查", "需求完整", "参数逻辑"], "entity"),
]

def detect_type_from_content(filename, content_preview):
    """根据文件名和正文前几行判断正确的 type"""
    text = (filename + "\n" + content_preview).lower()
    for keywords, type_val in CONTENT_RULES:
        for kw in keywords:
            if kw.lower() in text:
                return type_val
    return None  # 无法判定

def detect_type_from_filename(filename):
    """仅根据文件名判断（轻量版）"""
    name = filename.lower()
    rules = [
        (["sop", "工作流", "流程", "操作手册", "逃生舱"], "sop"),
        (["法律", "法规", "条例", "办法", "规定", "制度", "手册"], "reg"),
        (["案例", "教训", "faq", "经验", "复盘", "对策", "急救"], "case"),
        (["模板", "框架", "封面"], "template"),
        (["定义", "术语", "kpi", "指标", "标准", "规则", "模型", "引擎", "矩阵", "阈值", "评分"], "rule"),
        (["报告", "说明", "分析", "图谱", "数据", "索引", "桥接"], "doc"),
    ]
    for keywords, type_val in rules:
        for kw in keywords:
            if kw in name:
                return type_val
    return None

def get_frontmatter_info(filepath):
    """读取文件的 Frontmatter，返回 dict"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read(3000)  # 只读前3000字符
    except:
        try:
            with open(filepath, "r", encoding="gbk") as f:
                content = f.read(3000)
        except:
            return None, None, None

    if not content.startswith("---"):
        return None, content, "NO_FRONTMATTER"

    # 提取 Frontmatter 块
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content, "INVALID_FRONTMATTER"

    fm_text = parts[1]
    body_preview = parts[2][:500]

    info = {}
    for line in fm_text.strip().split("\n"):
        line = line.strip()
        if ":" in line and not line.startswith("#"):
            key, _, val = line.partition(":")
            info[key.strip()] = val.strip().strip('"').strip("'")

    return info, body_preview, "OK"

def get_id_prefix(id_value):
    """从 id 中提取前缀（如 rule-contract-xxx → rule）"""
    if not id_value:
        return None
    parts = id_value.split("-")
    if len(parts) >= 1:
        return parts[0].lower()
    return None

def main():
    print("=" * 60)
    print("WinClaw v1.3 — ID-Type 一致性扫描")
    print("=" * 60)

    if not os.path.exists(APPROVED):
        print(f"❌ 目录不存在: {APPROVED}")
        return

    # 收集所有 .md 文件
    all_files = []
    for root, dirs, files in os.walk(APPROVED):
        for f in files:
            if f.endswith(".md"):
                all_files.append(os.path.join(root, f))

    print(f"📊 扫描到 {len(all_files)} 个 .md 文件\n")

    # 分析每个文件
    inconsistent = []
    cannot_determine = []
    consistent = 0

    TYPE_TO_PREFIX = {
        "rule": "rule", "entity": "entity", "reg": "reg",
        "sop": "sop", "case": "case", "template": "template",
        "doc": "doc"
    }

    for fp in sorted(all_files):
        rel_path = os.path.relpath(fp, APPROVED)
        filename = os.path.basename(fp)

        info, body, status = get_frontmatter_info(fp)
        if status != "OK":
            continue

        current_type = info.get("type", "").lower().strip()
        current_id = info.get("id", "")

        if not current_type or not current_id:
            continue

        id_prefix = get_id_prefix(current_id)

        # 检查一致性
        expected_prefix = TYPE_TO_PREFIX.get(current_type)

        if id_prefix and expected_prefix and id_prefix == expected_prefix:
            consistent += 1
            continue

        # 不一致，需要判断正确 type
        # 用文件名 + body 内容判断
        correct_type = detect_type_from_content(filename, body)
        if not correct_type:
            correct_type = detect_type_from_filename(filename)

        if not correct_type or correct_type == current_type:
            # 无法判定，或当前已是最优
            cannot_determine.append({
                "path": rel_path,
                "current_type": current_type,
                "current_id": current_id,
                "reason": "无法从内容判定正确类型"
            })
            continue

        # 生成新的 id（替换前缀）
        new_prefix = TYPE_TO_PREFIX.get(correct_type, correct_type)
        if id_prefix:
            new_id = current_id.replace(id_prefix + "-", new_prefix + "-", 1)
        else:
            new_id = current_id

        inconsistent.append({
            "path": rel_path,
            "filename": filename,
            "current_type": current_type,
            "current_id": current_id,
            "correct_type": correct_type,
            "new_id": new_id,
            "id_prefix": id_prefix,
            "expected_prefix": TYPE_TO_PREFIX.get(correct_type)
        })

    # 输出报告
    print(f"📊 扫描结果：")
    print(f"   ✅ 一致: {consistent}")
    print(f"   ⚠️ 不一致(可修正): {len(inconsistent)}")
    print(f"   ❓ 无法判定: {len(cannot_determine)}")

    # 按业务域统计
    domain_stats = {}
    for item in inconsistent:
        domain = item["path"].split("\\")[0] if "\\" in item["path"] else "root"
        domain_stats[domain] = domain_stats.get(domain, 0) + 1

    # 写入提案文件
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("# ID-Type 前缀一致性修正提案\n\n")
        f.write(f"**生成时间**: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**扫描目录**: `_approved/`\n")
        f.write(f"**一致文件数**: {consistent}\n")
        f.write(f"**不一致文件数(可修正)**: {len(inconsistent)}\n")
        f.write(f"**无法判定文件数**: {len(cannot_determine)}\n\n")

        f.write("## 按业务域统计\n\n")
        f.write("| 业务域 | 不一致文件数 |\n")
        f.write("|--------|------------|\n")
        for d, c in sorted(domain_stats.items(), key=lambda x: -x[1]):
            f.write(f"| {d} | {c} |\n")
        f.write("\n")

        f.write("## 修正规则\n\n")
        f.write("以文件**内容性质**为准，同步修正 `type` 和 `id` 前缀：\n\n")
        f.write("| 内容性质 | type | id 前缀 |\n")
        f.write("|----------|------|----------|\n")
        f.write("| 定义/术语/KPI/指标/标准/规则/模型/引擎 | rule | rule- |\n")
        f.write("| 公司档案/供应商画像/台账/编码 | entity | entity- |\n")
        f.write("| 法律/法规/管理办法/条例/制度 | reg | reg- |\n")
        f.write("| 流程/SOP/工作流/操作手册 | sop | sop- |\n")
        f.write("| 案例/教训/FAQ/经验/复盘 | case | case- |\n")
        f.write("| 模板/框架/格式 | template | template- |\n")
        f.write("| 报告/说明/分析/图谱/数据 | doc | doc- |\n\n")

        f.write("## 修正清单（可自动修正）\n\n")
        f.write("| 文件路径 | 当前 type | 当前 id | 修正 type | 修正 id |\n")
        f.write("|----------|-----------|---------|-----------|--------|\n")
        for item in inconsistent:
            f.write(f"| `{item['path']}` | {item['current_type']} | `{item['current_id']}` | **{item['correct_type']}** | `{item['new_id']}` |\n")

        if cannot_determine:
            f.write(f"\n## ❓ 待人工判定（{len(cannot_determine)} 个）\n\n")
            f.write("| 文件路径 | 当前 type | 当前 id | 原因 |\n")
            f.write("|----------|-----------|---------|------|\n")
            for item in cannot_determine:
                f.write(f"| `{item['path']}` | {item['current_type']} | `{item['current_id']}` | {item['reason']} |\n")

        f.write("\n## 使用说明\n\n")
        f.write("1. 本提案为只读输出，**未修改任何原文件**\n")
        f.write("2. 请老板审阅修正清单，确认无误后批示执行\n")
        f.write("3. 批准后由 `id_type_batch_write.py` 执行批量写入\n")
        f.write("4. 写入前自动备份到 `_archive/id_type_fix_backup_YYYYMMDD/`\n")
        f.write("5. 写入后回读验证每个文件的 type 和 id 是否一致\n")

    print(f"\n✅ 提案已生成: {OUTPUT}")
    print(f"   可修正: {len(inconsistent)} 个")
    print(f"   待人工判定: {len(cannot_determine)} 个")

if __name__ == "__main__":
    main()
