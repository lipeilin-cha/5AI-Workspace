#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
faq_incubator.py - FAQ 孵化器

功能：
1. 扫描会话日志，提取高频问题
2. 同一语义问题 ≥ 3 次 → 生成 faq_candidate
3. 支持人工转正

用法：
    python faq_incubator.py                  # 扫描并孵化
    python faq_incubator.py --scan           # 仅扫描
    python faq_incubator.py --promote <id>   # 转正

路径：
    候选: C:\\WinClaw_Vault\\wiki\\faq\\candidates\\
    正式: C:\\WinClaw_Vault\\_approved\\faqs\\
"""

import os
import sys
import re
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
CANDIDATE_DIR = os.path.join(WINCLAW_HOME, "wiki", "faq", "candidates")
FAQ_DIR = os.path.join(WINCLAW_HOME, "_approved", "faqs")
LOG_PATH = os.path.join(WINCLAW_HOME, "logs", "faq.log")

WINDOW_DAYS = 30
MIN_COUNT = 3

def normalize_text(text):
    """标准化文本"""
    text = text.lower()
    text = re.sub(r"[，。！？、；：“”‘’（）\\.,!?;:()“”‘’']", " ", text)
    text = re.sub(r'\s+', ' ', text).strip()
    stopwords = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
    words = [w for w in text.split() if w not in stopwords]
    return ' '.join(words)

def get_question_hash(question):
    return hashlib.md5(normalize_text(question).encode()).hexdigest()[:8]

def scan_questions():
    """扫描问题（从日志中提取）"""
    groups = defaultdict(list)

    # 从对话日志提取
    conv_log = os.path.join(WINCLAW_HOME, "logs", "conversation.log")
    if os.path.exists(conv_log):
        with open(conv_log, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if "?" in line or "？" in line or "如何" in line or "怎么" in line:
                    # 提取问题句
                    question = line.strip()
                    if len(question) > 10 and len(question) < 200:
                        h = get_question_hash(question)
                        groups[h].append(question)

    return groups

def create_candidate(group_hash, questions):
    """创建 FAQ 候选"""
    os.makedirs(CANDIDATE_DIR, exist_ok=True)

    main_question = max(set(questions), key=questions.count)
    candidate_path = os.path.join(CANDIDATE_DIR, f"faq_candidate_{group_hash}.md")

    content = [
        "---",
        "id: faq-%s" % group_hash,
        "type: faq-candidate",
        "status: pending",
        "reviewed: false",
        "occurrences: %d" % len(questions),
        "---",
        "",
        f"# FAQ 候选: {main_question}",
        "",
        f"**哈希**: {group_hash}",
        f"**出现次数**: {len(questions)}",
        f"**首次出现**: {datetime.now().strftime('%Y-%m-%d')}",
        f"**状态**: 待审核",
        "",
        "## 相似问题",
        ""
    ]
    for q in set(questions):
        content.append(f"- {q}")

    content.extend([
        "",
        "## 建议答案",
        "",
        "> 请在此填写答案",
        "",
        "## 审核",
        "",
        "- [ ] 人工审核通过",
        "- [ ] 移入正式 FAQ",
        "",
        "---",
        f"*创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
    ])

    with open(candidate_path, "w", encoding="utf-8") as f:
        f.write("\n".join(content))

    return candidate_path

def promote_candidate(candidate_id):
    """转正候选 FAQ"""
    candidate_path = os.path.join(CANDIDATE_DIR, candidate_id)
    if not os.path.exists(candidate_path):
        print(f"[ERROR] 候选文件不存在: {candidate_id}")
        return

    os.makedirs(FAQ_DIR, exist_ok=True)
    target_path = os.path.join(FAQ_DIR, candidate_id)

    with open(candidate_path, "r", encoding="utf-8") as f:
        content = f.read()

    content = content.replace("状态: 待审核", "状态: 已审核")
    content = content.replace("reviewed: false", "reviewed: true")
    content = content.replace("status: pending", "status: approved")
    content = content.replace("## 审核", "## 审核\n\n- [x] 人工审核通过\n- [x] 移入正式 FAQ")

    with open(target_path, "w", encoding="utf-8") as f:
        f.write(content)

    os.remove(candidate_path)
    print(f"[OK] FAQ 已转正: {candidate_id}")



def list_candidates():
    """列出候选 FAQ 与复核状态（§3.5.6-1 人工复核标记）"""
    if not os.path.isdir(CANDIDATE_DIR):
        print("CANDIDATES=0")
        return
    files = sorted(os.listdir(CANDIDATE_DIR))
    files = [f for f in files if f.endswith(".md")]
    reviewed = 0
    pending = 0
    print("CANDIDATES=%d" % len(files))
    for fn in files:
        fp = os.path.join(CANDIDATE_DIR, fn)
        try:
            txt = open(fp, encoding="utf-8").read(800)
        except Exception:
            txt = ""
        is_reviewed = "reviewed: true" in txt or "[x] 人工审核通过" in txt
        status = "REVIEWED" if is_reviewed else "PENDING"
        if is_reviewed:
            reviewed += 1
        else:
            pending += 1
        print("  %s %s" % (status, fn))
    print("REVIEWED=%d PENDING=%d" % (reviewed, pending))
def main():
    import argparse
    parser = argparse.ArgumentParser(description="FAQ 孵化器")
    parser.add_argument("--scan", action="store_true", help="仅扫描")
    parser.add_argument("--promote", help="转正候选 FAQ")
    parser.add_argument("--list", action="store_true", help="列出候选与复核状态（§3.5.6-1）")
    args = parser.parse_args()

    if args.list:
        list_candidates()
        return

    if args.promote:
        promote_candidate(args.promote)
        return

    groups = scan_questions()
    print(f"[INFO] 扫描到 {len(groups)} 个问题组")

    candidates = 0
    for h, questions in groups.items():
        if len(questions) >= MIN_COUNT:
            candidate_path = os.path.join(CANDIDATE_DIR, f"faq_candidate_{h}.md")
            if not os.path.exists(candidate_path):
                path = create_candidate(h, questions)
                print(f"[OK] 创建候选: {path}")
                candidates += 1

    print(f"[INFO] 孵化完成: 创建 {candidates} 个候选")

if __name__ == "__main__":
    main()