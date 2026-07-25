#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
faq_incubator.py — WinClaw v1.4 FAQ 孵化器
监听对话中反复出现的高频/高价值问答，达到阈值后自动生成 faq-* 提案。

命中阈值策略（§2.5.4）:
  - 同一语义问题 ≥ 3 次触发 → 在 _staging/ 生成 faq-* 提案
  - 人工标记"高价值" → 立即触发（hits=3 模拟）
  - 180 天无引用 → 自动降级移入 _archive/obsolete_faqs/

用法:
  python faq_incubator.py --question "xxx" --answer "yyy"     # 单条问答注册
  python faq_incubator.py --question "xxx" --answer "yyy" --high-value   # 高价值标记
  python faq_incubator.py --check-expiry                         # 检查过期
  python faq_incubator.py --stats                                # 统计状态
"""

import os, re, yaml, json, hashlib
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# === 配置 ===
STAGING = Path(r"C:\WinClaw_Vault\_staging")
APPROVED = Path(r"C:\WinClaw_Vault\_approved")
OBSOLETE = Path(r"C:\WinClaw_Vault\_archive\obsolete_faqs")
FAQ_DB = STAGING / "faq_incubator_state.json"
HIT_THRESHOLD = 3  # §2.5.4: ≥ 3 次命中触发
EXPIRY_DAYS = 180  # §2.5.4: 180 天无引用降级

FM_RE = re.compile(r'^---\s*\n(.*?)\n---', re.DOTALL | re.MULTILINE)


class FaqState:
    """管理 FAQ 命中状态（持久化到 JSON）"""

    def __init__(self, db_path=FAQ_DB):
        self.db_path = db_path
        self.data = self._load()

    def _load(self):
        if self.db_path.exists():
            try:
                raw = self.db_path.read_text(encoding="utf-8")
                return json.loads(raw)
            except (json.JSONDecodeError, Exception):
                pass
        return {
            "questions": {},     # question_hash -> {question, answer, hits, first_seen, last_seen, promoted, high_value}
            "faq_proposals": [], # 已生成的提案文件名列表
            "last_check": None,
        }

    def _save(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def hash(self, text):
        return hashlib.md5(text.strip().lower().encode("utf-8")).hexdigest()[:12]

    def register(self, question, answer, high_value=False):
        qh = self.hash(question)
        now = datetime.now().isoformat()[:19]

        if qh not in self.data["questions"]:
            self.data["questions"][qh] = {
                "question": question.strip(),
                "answer": answer.strip(),
                "hits": 0,
                "first_seen": now,
                "last_seen": now,
                "promoted": False,
                "high_value": False,
            }

        entry = self.data["questions"][qh]
        entry["hits"] += 1
        entry["last_seen"] = now
        if high_value:
            entry["high_value"] = True

        # 更新 answer（保留最新版本）
        if answer:
            entry["answer"] = answer.strip()

        self._save()

        # 判断是否达到阈值
        if (entry["hits"] >= HIT_THRESHOLD or entry["high_value"]) and not entry["promoted"]:
            return self._promote(qh)
        return None

    def _promote(self, qh):
        """提升为 FAQ 候选提案"""
        entry = self.data["questions"][qh]
        entry["promoted"] = True

        # 生成 faq-* 文件名
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = re.sub(r'[^\w]', '_', entry["question"][:20])
        filename = f"faq-{safe_name}-{ts}.md"

        # 构建 frontmatter
        fm = {
            "id": f"faq-{safe_name}",
            "title": entry["question"],
            "type": "faq",
            "status": "draft",
            "trust_level": "L1",
            "lifecycle_state": "draft",
            "owner": "faq_incubator",
            "created": datetime.now().strftime("%Y-%m-%d"),
            "updated": datetime.now().strftime("%Y-%m-%d"),
            "tags": ["faq", "auto-generated"],
            "hits": entry["hits"],
            "related": [],
        }

        content = f"---\n{yaml.dump(fm, allow_unicode=True, sort_keys=False, default_flow_style=False).strip()}\n---\n\n"
        content += f"## Q: {entry['question']}\n\n"
        content += f"A: {entry['answer']}\n\n"
        content += "---\n"
        content += f"_由 faq_incubator 于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 自动生成（共 {entry['hits']} 次命中）_\n"

        fpath = STAGING / filename
        fpath.write_text(content, encoding="utf-8")
        self.data["faq_proposals"].append(filename)
        self._save()

        return fpath

    def check_expiry(self):
        """检查已提提案的引用状态，超 180 天降级"""
        expired = []
        now = datetime.now()

        for filename in self.data["faq_proposals"]:
            fpath = STAGING / filename
            if not fpath.exists():
                continue
            mtime = datetime.fromtimestamp(fpath.stat().st_mtime)
            if (now - mtime).days >= EXPIRY_DAYS:
                # 移入归档
                OBSOLETE.mkdir(parents=True, exist_ok=True)
                fpath.rename(OBSOLETE / filename)
                expired.append(filename)

        self._save()
        return expired

    def stats(self):
        """返回状态统计"""
        qs = self.data["questions"]
        promoted = sum(1 for e in qs.values() if e["promoted"])
        pending = sum(1 for e in qs.values() if e["hits"] >= HIT_THRESHOLD and not e["promoted"])
        total = len(qs)
        return {
            "total_questions": total,
            "promoted": promoted,
            "pending": pending,
            "hits_distribution": sorted(
                [(q["question"][:30], q["hits"]) for q in qs.values()],
                key=lambda x: -x[1]
            )[:10],
        }


def main():
    import argparse
    parser = argparse.ArgumentParser(description="WinClaw v1.4 FAQ 孵化器")
    parser.add_argument("--question", help="用户问题")
    parser.add_argument("--answer", help="标准答案")
    parser.add_argument("--high-value", action="store_true", help="标记为高价值")
    parser.add_argument("--check-expiry", action="store_true", help="检查过期 FAQ")
    parser.add_argument("--stats", action="store_true", help="统计状态")
    args = parser.parse_args()

    state = FaqState()

    if args.stats:
        st = state.stats()
        print(f"[faq_incubator] 统计\n"
              f"  总注册问题: {st['total_questions']}\n"
              f"  已提升为FAQ: {st['promoted']}\n"
              f"  待提升(≥{HIT_THRESHOLD}次): {st['pending']}")
        if st["hits_distribution"]:
            print("  ── 命中排行 ──")
            for q, h in st["hits_distribution"]:
                print(f"    {h}次: {q}")
        return

    if args.check_expiry:
        expired = state.check_expiry()
        if expired:
            for f in expired:
                print(f"[faq_incubator] 过期降级: {f} → {OBSOLETE}")
        else:
            print("[faq_incubator] 无过期 FAQ")
        return

    if args.question:
        result = state.register(args.question, args.answer or "", args.high_value)
        if result:
            print(f"[faq_incubator] 🎉 达到阈值！提案已生成: {result}")
        else:
            entry = state.data["questions"].get(state.hash(args.question))
            if entry:
                remain = HIT_THRESHOLD - entry["hits"]
                print(f"[faq_incubator] 已注册（{entry['hits']}/{HIT_THRESHOLD}次），还需{remain}次触发")
            else:
                print("[faq_incubator] 已注册（首次）")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
