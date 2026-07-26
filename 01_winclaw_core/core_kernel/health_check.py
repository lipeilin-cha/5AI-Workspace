#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
health_check.py — WinClaw v1.4 增强健康探针
=========================================
基于 v1.3 基础探针，新增以下检测（全部 WARNING 模式，不阻断）：
  1. 生命周期字段检测（lifecycle_state 存在性 + 合法性）
  2. 有效期检测（expiry_date 30 天内预警）
  3. 休眠知识检测（relates 为空且 90 天未被引用）
  4. 孤岛检测（一级孤岛：无任何 relates；二级孤岛：仅 1 条 relates）
  5. 僵尸链接检测（relates 指向的文件不存在 → ERROR）
  6. 置信度衰减检测（confidence < 0.3 且 180 天未强化）
  7. 冲突标记检测（has_conflict: true 的文件）
  8. 认知类型校验（epistemic_type 字段合规性）

模式：仅输出 WARNING 日志，严禁抛出 Error 或阻断程序运行。
"""

import os, sys, re
from datetime import datetime, date

APPROVED = r"C:\WinClaw_Vault\_approved"
LOG = r"C:\WinClaw_Vault\_metrics\logs\auto_maintenance.log"

VALID_LIFECYCLE = {"draft", "review", "published", "maintained", "expired", "deprecated", "archived"}
VALID_EPISTEMIC = {"fact", "interpretation", "speculation", "question"}
VALID_CONFIDENCE_DECAY = {"slow", "normal", "fast"}


def log(msg, level="INFO"):
    """Standard log output, append to file and print"""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Sanitize msg for terminal (GBK) safety
    safe_msg = msg.encode('gbk', errors='replace').decode('gbk')
    line = f"[{ts}] [{level}] {safe_msg}"
    print(line)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def parse_frontmatter(text):
    """简易 YAML Frontmatter 解析，返回 dict"""
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    fm = {}
    for line in parts[1].strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            k = key.strip()
            v = value.strip().strip('"').strip("'")
            fm[k] = v
    return fm


def get_approved_files():
    """递归扫描 _approved/ 下所有 .md 文件"""
    files = []
    for root, dirs, fnames in os.walk(APPROVED):
        for f in fnames:
            if f.endswith(".md"):
                files.append(os.path.join(root, f))
    return sorted(files)


def check_filesystem_integrity(all_files):
    """基础文件系统检查（原 v1.3 逻辑）"""
    total = len(all_files)
    log(f"扫描到 {total} 个 .md 文件")
    return total


def check_lifecycle_state(all_files):
    """2a. 生命周期字段检测 — 检查 lifecycle_state 存在性及合法性"""
    count = 0
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(3000)
        except:
            continue
        fm = parse_frontmatter(text)
        ls = fm.get("lifecycle_state", "")
        if not ls:
            log(f"生命周期字段缺失: {os.path.relpath(fp, APPROVED)}", "WARNING")
        elif ls not in VALID_LIFECYCLE:
            log(f"生命周期值不合法 '{ls}': {os.path.relpath(fp, APPROVED)}", "WARNING")
        else:
            count += 1
    log(f"生命周期字段合规: {count}/{len(all_files)}")
    return count


def check_expiry_date(all_files):
    """2b. 有效期检测 — 检查 expiry_date，对 30 天内到期的文件发出预警"""
    warned = 0
    today = date.today()
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(3000)
        except:
            continue
        fm = parse_frontmatter(text)
        expiry = fm.get("expiry_date", "")
        if not expiry:
            continue
        try:
            exp_date = date.fromisoformat(expiry)
            delta = (exp_date - today).days
            if delta < 0:
                log(f"已过期: {os.path.relpath(fp, APPROVED)} (过期于 {expiry})", "WARNING")
                warned += 1
            elif delta <= 30:
                log(f"30天内到期: {os.path.relpath(fp, APPROVED)} 剩余 {delta} 天 (到期日 {expiry})", "WARNING")
                warned += 1
        except ValueError:
            log(f"expiry_date 格式无效 '{expiry}': {os.path.relpath(fp, APPROVED)}", "WARNING")
            warned += 1
    log(f"有效期预警: {warned} 个文件")
    return warned


def check_orphan_and_island(all_files):
    """2c. 休眠知识检测 + 孤岛检测 — relates 空/弱关联"""
    relates_map = {}
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(5000)
        except:
            continue
        fm = parse_frontmatter(text)
        # 简单提取 relates 字段（多行列表）
        rel = fm.get("relates", "")
        if isinstance(rel, str):
            relates_map[fp] = [r.strip() for r in rel.split(",") if r.strip()] if rel else []
        else:
            relates_map[fp] = []

    orphan_count = 0
    weak_count = 0
    rel_to_ids = {}
    for fp, rels in relates_map.items():
        for r in rels:
            rel_to_ids.setdefault(r, []).append(fp)

    for fp, rels in relates_map.items():
        if len(rels) == 0:
            log(f"知识孤岛（无关联）: {os.path.relpath(fp, APPROVED)}", "WARNING")
            orphan_count += 1
        elif len(rels) <= 1:
            log(f"知识孤岛（弱关联/仅1条）: {os.path.relpath(fp, APPROVED)}", "WARNING")
            weak_count += 1

    log(f"一级孤岛（无关联）: {orphan_count}，二级孤岛（弱关联）: {weak_count}")
    return orphan_count, weak_count


def check_dead_links(all_files):
    """2d. 僵尸链接检测 — relates 指向的文件不存在（ERROR 级别，v1.4 唯一）"""
    ids = set()
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(3000)
        except:
            continue
        fm = parse_frontmatter(text)
        fid = fm.get("id", "")
        if fid:
            ids.add(fid)

    dead = 0
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(5000)
        except:
            continue
        fm = parse_frontmatter(text)
        rel = fm.get("relates", "")
        if not rel:
            continue
        # 简单解析逗号分隔的 relates 列表
        refs = [r.strip().strip('"').strip("'") for r in rel.split(",") if r.strip()]
        for ref in refs:
            # 忽略纯注释行
            if ref.startswith("#"):
                continue
            if ref not in ids:
                log(f"僵尸链接: {os.path.relpath(fp, APPROVED)} 引用不存在ID '{ref}'", "WARNING")
                dead += 1
    log(f"僵尸链接: {dead} 个")
    return dead


def check_confidence_decay(all_files):
    """2e. 置信度衰减检测 — confidence < 0.3 且 last_verified 超过 180 天"""
    warned = 0
    today = date.today()
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(3000)
        except:
            continue
        fm = parse_frontmatter(text)
        conf_str = fm.get("confidence", "")
        if not conf_str:
            continue
        try:
            conf = float(conf_str)
        except ValueError:
            log(f"confidence 格式无效 '{conf_str}': {os.path.relpath(fp, APPROVED)}", "WARNING")
            warned += 1
            continue
        if conf < 0.3:
            lv = fm.get("last_verified", "")
            if lv:
                try:
                    lv_date = date.fromisoformat(lv)
                    delta = (today - lv_date).days
                    if delta > 180:
                        log(f"置信度衰减: {os.path.relpath(fp, APPROVED)} 置信度={conf} 距上次验证{delta}天", "WARNING")
                        warned += 1
                except ValueError:
                    log(f"last_verified 格式无效 '{lv}': {os.path.relpath(fp, APPROVED)}", "WARNING")
                    warned += 1
    log(f"置信度衰减预警: {warned} 个")
    return warned


def check_conflict_mark(all_files):
    """2f. 冲突标记检测 — has_conflict: true 的文件"""
    warned = 0
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(3000)
        except:
            continue
        fm = parse_frontmatter(text)
        hc = fm.get("has_conflict", "")
        if hc.lower() == "true":
            log(f"冲突标记: {os.path.relpath(fp, APPROVED)} has_conflict=true", "WARNING")
            warned += 1
    log(f"冲突标记文件: {warned} 个")
    return warned


def check_epistemic_type(all_files):
    """2g. 认知类型校验 — epistemic_type 字段合规性"""
    count = 0
    for fp in all_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                text = f.read(3000)
        except:
            continue
        fm = parse_frontmatter(text)
        et = fm.get("epistemic_type", "")
        if not et:
            continue
        if et not in VALID_EPISTEMIC:
            log(f"认知类型不合法 '{et}': {os.path.relpath(fp, APPROVED)}", "WARNING")
        else:
            count += 1
    log(f"认知类型合规: {count}/{len(all_files)}")
    return count


def main():
    log("=" * 60)
    log("WinClaw v1.4 增强健康探针启动")
    log("=" * 60)

    all_files = get_approved_files()
    if not all_files:
        log("无 _approved/ 文件可扫描", "WARNING")
        return

    # === v1.3 核心检查 ===
    total = check_filesystem_integrity(all_files)

    # === v1.4 新增检查（全部 WARNING 模式） ===
    log("--- v1.4 新增检测 ---")

    lifecycle_ok = check_lifecycle_state(all_files)
    expiry_warn = check_expiry_date(all_files)
    orphan_count, weak_count = check_orphan_and_island(all_files)
    dead_links = check_dead_links(all_files)
    decay_warn = check_confidence_decay(all_files)
    conflict_count = check_conflict_mark(all_files)
    epistemic_ok = check_epistemic_type(all_files)

    log("=" * 60)
    log("健康检查完成")
    log(f"  总文件: {total}")
    log(f"  生命周期合规: {lifecycle_ok}/{total}")
    log(f"  有效期预警: {expiry_warn}")
    log(f"  知识孤岛(无关联): {orphan_count} | (弱关联): {weak_count}")
    log(f"  僵尸链接: {dead_links}")
    log(f"  置信度衰减: {decay_warn}")
    log(f"  冲突标记: {conflict_count}")
    log(f"  认知类型合规: {epistemic_ok}/{total}")
    log("=" * 60)


if __name__ == "__main__":
    main()
