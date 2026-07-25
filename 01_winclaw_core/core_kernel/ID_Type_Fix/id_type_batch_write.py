#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
id_type_batch_write.py
WinClaw v1.3 — ID-Type 前缀一致性批量修正脚本

用法：
  python id_type_batch_write.py --dry-run    # 预览模式（不修改文件）
  python id_type_batch_write.py --execute     # 执行写入（自动备份 + 回读验证）

安全机制：
  1. dry-run 模式不碰任何文件
  2. execute 模式先备份到 _archive/id_type_fix_backup_YYYYMMDD/
  3. 每个文件写入后回读验证
  4. 无法判定的文件跳过，列入报告
"""

import os
import re
import sys
import shutil
import datetime
import argparse

APPROVED = r"C:\WinClaw_Vault\_approved"
BACKUP_ROOT = r"C:\WinClaw_Vault\_archive"
PROPOSAL = r"C:\WinClaw_Vault\_staging\id_type_fix_proposal.md"

# ============================================================
# 内容性质判定规则（与提案脚本一致）
# ============================================================
CONTENT_RULES = [
    (["sop", "工作流", "流程", "操作手册", "逃生舱", "工作区管理"], "sop"),
    (["法律", "法规", "条例", "办法", "规定", "制度", "管理办法", "管理规定", "手册"], "reg"),
    (["案例", "教训", "faq", "经验", "复盘", "对策", "急救", "常见问题", "改善案例", "失败案例"], "case"),
    (["模板", "框架", "封面", "目录模板", "结构"], "template"),
    (["定义", "术语", "kpi", "指标", "标准", "规则", "模型", "引擎", "矩阵", "阈值", "评分",
      "权重", "校验", "预警", "预测", "决策", "趋势", "比价", "报价", "价格", "成本",
      "风险", "合规", "审查", "审核", "评估", "评价", "考核", "资质", "围标", "废标",
      "无效响应", "投标决策", "标书", "招标文件", "评审", "谈判", "降本", "采购方式",
      "金额阈值", "控制价", "非招标", "紧急采购", "直接采购", "唯一性", "参数冲突",
      "知识库与制度", "法规索引", "合规红线", "法规库"], "rule"),
    (["报告", "说明", "分析", "图谱", "数据", "索引", "台账", "编码", "清单", "桥接表",
      "moc", "knowledge", "knowlege", "数据源", "数据字典", "报表模板", "历史采购",
      "历史投标", "历史中标", "整改跟踪", "用户偏好", "行业对标", "现金流", "异常案例",
      "需求审查", "需求完整", "参数逻辑", "采购文件", "采购价格基准", "采购商机",
      "采购文件模板", "采购管理制度", "采购风险预警", "采购合同风险", "采购合规审查",
      "采购需求表", "采购需求审查", "采购方式决策", "采购谈判", "采购趋势", "采购失败",
      "采购常见问题", "采购文件常见", "采购文件编制", "采购谈判案例", "采购降本",
      "采购需求审查案例", "采购合规审查流程", "供应商知识图", "供应商风险事",
      "市场调研流程", "比价案例库", "供应商档案管", "价格谈判策略", "供应商年度评",
      "采购评审专家和", "采购需求变更", "采购需求表", "中华人民共和", "河北省实施中",
      "雄安北排公司", "公司采购评审", "合同法律风险", "北京排水集团", "雄安京水合同",
      "投标管理工作", "投标能力矩阵", "投标逃生舱手", "招标信息源清", "术语与定义",
      "商机品类匹配", "历史投标索引", "六阶段投标流", "投标流程制度", "投标管理知识",
      "经营分析工作", "经营逃生舱手", "经营管理工作", "术语与定义", "数据字典",
      "数据源说明", "报表模板库", "公司信息", "经营分析知识", "经营分析常见",
      "异常案例库", "现金流预警案", "行业对标数据", "经营改善案例", "历史报告索引",
      "kpi指标体", "kpi指标说", "合同审核制度", "合同管理知识", "合同法律风险",
      "北京排水集团", "雄安北排合同", "雄安京水合同"], "doc"),
    (["公司信息", "供应商画像", "供应商分级", "供应商能力", "供应商档案", "供应商风险",
      "供应商推荐", "联合体", "国产替代", "原材料价格", "招标信息源", "历史采购",
      "历史投标", "数据源", "数据字典", "报表模板", "编码体系", "台账", "能力矩阵",
      "需求表", "整改跟踪", "用户偏好", "行业对标", "现金流", "异常案例", "需求审查",
      "需求完整", "参数逻辑"], "entity"),
]

TYPE_TO_PREFIX = {
    "rule": "rule", "entity": "entity", "reg": "reg",
    "sop": "sop", "case": "case", "template": "template",
    "doc": "doc"
}

def detect_type(filename, content_preview):
    text = (filename + "\n" + content_preview).lower()
    for keywords, type_val in CONTENT_RULES:
        for kw in keywords:
            if kw.lower() in text:
                return type_val
    return None

def read_frontmatter(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read(5000)
    except:
        try:
            with open(filepath, "r", encoding="gbk") as f:
                content = f.read(5000)
        except:
            return None, None, "READ_ERROR"

    if not content.startswith("---"):
        return None, content, "NO_FRONTMATTER"

    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content, "INVALID_FRONTMATTER"

    fm_text = parts[1]
    body = parts[2][:500]

    info = {}
    for line in fm_text.strip().split("\n"):
        line = line.strip()
        if ":" in line and not line.startswith("#"):
            key, _, val = line.partition(":")
            info[key.strip()] = val.strip().strip('"').strip("'")

    return info, body, "OK"

def write_frontmatter(filepath, info, original_content):
    """重建文件，Frontmatter 部分用更新后的 info，正文不变"""
    # 重新构建 Frontmatter 文本
    fm_lines = ["---"]
    for k, v in info.items():
        if isinstance(v, str) and (" " in v or ":" in v):
            fm_lines.append(f'{k}: "{v}"')
        else:
            fm_lines.append(f"{k}: {v}")
    fm_lines.append("---")

    new_fm = "\n".join(fm_lines) + "\n"

    # 找到正文（去掉原来的 --- 包裹的 Frontmatter）
    parts = original_content.split("---", 2)
    if len(parts) >= 3:
        body = parts[2].lstrip("\n")
    else:
        body = original_content

    new_content = new_fm + body

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)

def main():
    parser = argparse.ArgumentParser(description="ID-Type 一致性批量修正")
    parser.add_argument("--dry-run", action="store_true", help="预览模式，不修改文件")
    parser.add_argument("--execute", action="store_true", help="执行写入模式")
    args = parser.parse_args()

    if not args.dry_run and not args.execute:
        print("❌ 必须指定 --dry-run 或 --execute")
        print("   预览: python id_type_batch_write.py --dry-run")
        print("   执行: python id_type_batch_write.py --execute")
        sys.exit(1)

    mode = "DRY-RUN（预览）" if args.dry_run else "EXECUTE（写入）"
    print(f"🔧 模式: {mode}")
    print(f"📂 扫描目录: {APPROVED}")

    if not os.path.exists(APPROVED):
        print(f"❌ 目录不存在: {APPROVED}")
        sys.exit(1)

    # 收集文件
    all_files = []
    for root, dirs, files in os.walk(APPROVED):
        for f in files:
            if f.endswith(".md"):
                all_files.append(os.path.join(root, f))

    print(f"📊 扫描到 {len(all_files)} 个 .md 文件\n")

    # 备份目录
    date_str = datetime.datetime.now().strftime("%Y%m%d")
    backup_dir = os.path.join(BACKUP_ROOT, f"id_type_fix_backup_{date_str}")

    # 扫描 + 修正
    modified = 0
    skipped = 0
    errors = 0
    error_list = []
    skip_list = []

    for fp in sorted(all_files):
        rel_path = os.path.relpath(fp, APPROVED)
        filename = os.path.basename(fp)

        info, body, status = read_frontmatter(fp)
        if status != "OK":
            skipped += 1
            skip_list.append((rel_path, f"Frontmatter 异常: {status}"))
            continue

        current_type = info.get("type", "").lower().strip()
        current_id = info.get("id", "")

        if not current_type or not current_id:
            skipped += 1
            skip_list.append((rel_path, "缺少 type 或 id 字段"))
            continue

        id_prefix = current_id.split("-")[0].lower() if current_id else ""
        expected_prefix = TYPE_TO_PREFIX.get(current_type)

        # 如果已经一致，跳过
        if id_prefix == expected_prefix:
            continue

        # 需要修正：判断正确的 type
        correct_type = detect_type(filename, body)
        if not correct_type:
            # 用文件名再试一次
            correct_type = detect_type(filename, "")

        if not correct_type or correct_type == current_type:
            skipped += 1
            skip_list.append((rel_path, f"无法判定正确类型 (当前: {current_type})"))
            continue

        # 生成新 id
        new_prefix = TYPE_TO_PREFIX.get(correct_type, correct_type)
        new_id = re.sub(r'^[^-]+-', new_prefix + '-', current_id, count=1)

        if args.dry_run:
            print(f"  [预览] {rel_path}")
            print(f"         type: {current_type} → {correct_type}")
            print(f"         id:   {current_id} → {new_id}")
            modified += 1
            continue

        # EXECUTE 模式
        try:
            # 1. 备份原文件
            rel_backup = os.path.relpath(fp, APPROVED)
            backup_path = os.path.join(backup_dir, rel_backup)
            os.makedirs(os.path.dirname(backup_path), exist_ok=True)
            shutil.copy2(fp, backup_path)

            # 2. 修改 Frontmatter
            info["type"] = correct_type
            info["id"] = new_id

            # 读原文件全文
            with open(fp, "r", encoding="utf-8") as f:
                original = f.read()

            write_frontmatter(fp, info, original)

            # 3. 回读验证
            verify_info, _, _ = read_frontmatter(fp)
            if verify_info and verify_info.get("type") == correct_type and verify_info.get("id") == new_id:
                modified += 1
                print(f"  ✅ {rel_path}: {current_type}→{correct_type}, id 已更新")
            else:
                errors += 1
                error_list.append((rel_path, "回读验证失败"))
                print(f"  ❌ {rel_path}: 回读验证失败！")

        except Exception as e:
            errors += 1
            error_list.append((rel_path, str(e)))
            print(f"  ❌ {rel_path}: {e}")

    # 汇总
    print(f"\n{'=' * 50}")
    print(f"📊 修正结果汇总")
    print(f"{'=' * 50}")
    print(f"   ✅ 已修正: {modified}")
    print(f"   ⏭️  跳过:   {skipped}")
    print(f"   ❌ 错误:   {errors}")

    if skipped > 0:
        print(f"\n⏭️  跳过列表（前20个）:")
        for path, reason in skip_list[:20]:
            print(f"   - {path}: {reason}")

    if errors > 0:
        print(f"\n❌ 错误列表:")
        for path, reason in error_list:
            print(f"   - {path}: {reason}")

    if args.execute and modified > 0:
        print(f"\n💾 备份位置: {backup_dir}")
        print(f"🔧 验证命令: python id_type_verify.py")

    if args.dry_run:
        print(f"\n⚠️  这是预览模式，未修改任何文件。")
        print(f"   确认无误后运行: python id_type_batch_write.py --execute")

if __name__ == "__main__":
    main()
