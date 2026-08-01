#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.0 - Six-Step Gate (六步法准入闸门)
================================================
功能：将 SOUL.md 中的「任务准入六步法」从文本约束升级为机制约束。

架构（双钩子，解决 pre-commit 阶段拿不到最终 commit message 的时序问题）：
  Phase 3a (pre-commit):  six_step_gate.py --pre-commit
      检查暂存区是否有代码级变更（agents/ 或 tools/ 下 .py）。
      若有时，要求提交消息含六步法证据——但 pre-commit 阶段消息未最终确定，
      故本阶段只做"存在性预检"：若有代码变更，记录 pending 状态。
  Phase 3b (commit-msg):  six_step_gate.py --commit-msg <msgfile>
      这是最终裁决：读取 .git/COMMIT_EDITMSG（commit-msg 钩子阶段消息已确定），
      校验六步法证据（six-step: all / 关键词 ≥3）。失败则 exit 1 阻断提交。

豁免机制：
  - 纯文档提交（无代码变更）→ 自动放行
  - SKIP_SIX_STEP=1 → 放行（审计记录到 logs/six_step_violations.log）

用法：
  python tools/six_step_gate.py --pre-commit            # pre-commit 钩子调用（预检）
  python tools/six_step_gate.py --commit-msg <file>     # commit-msg 钩子调用（最终裁决）
  python tools/six_step_gate.py --check --msg "..."     # 手动检查

退出码：0 = 通过 | 1 = 阻断
"""

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime

# ============ 六步法关键词（对齐 SOUL.md 任务准入协议） ============
SIX_STEP_KEYWORDS = [
    "理解", "拆解", "提出需求", "制定方案", "验收", "最终确认",
    "理解任务", "拆解需求", "定验收", "定标", "确认",
]

SIX_STEP_DECL_RE = re.compile(
    r"six-step\s*[:：]\s*(all|\d+(?:[,\s，、]+\d+)*)",
    re.IGNORECASE,
)

CODE_PATTERNS = [
    r"agents/.*\.py$",
    r"tools/.*\.py$",
    r"01_winclaw_core/.*\.py$",
    r"scripts?/.*\.py$",
    r"\.githooks/",
]

MIN_KEYWORD_HIT = 3


class SixStepGate:
    def __init__(self):
        self.home = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
        self.violation_log = os.path.join(self.home, "logs", "six_step_violations.log")

    def log(self, kind, context):
        os.makedirs(os.path.dirname(self.violation_log), exist_ok=True)
        ts = datetime.now().isoformat()
        with open(self.violation_log, "a", encoding="utf-8") as f:
            f.write(f'[{ts}] {kind} context="{context}"\n')

    def staged_files(self):
        try:
            out = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            return [l.strip() for l in out.stdout.splitlines() if l.strip()]
        except Exception:
            return []

    def has_code_changes(self, files):
        for f in files:
            for pat in CODE_PATTERNS:
                if re.search(pat, f):
                    return True
        return False

    def read_msg_file(self, path):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                return f.read().strip()
        except Exception:
            return ""

    def six_step_evidence(self, msg):
        m = SIX_STEP_DECL_RE.search(msg)
        if m:
            decl = m.group(1)
            if decl.lower() == "all":
                return True, "six-step: all（全部六步已准入）"
            steps = re.split(r"[,\s，、]+", decl)
            if len(steps) >= 3:
                return True, f"six-step: {','.join(steps)}（{len(steps)} 步已准入）"
            return False, f"six-step 声明步骤数不足（{len(steps)} < 3）"
        hits = [k for k in SIX_STEP_KEYWORDS if k in msg]
        if len(hits) >= MIN_KEYWORD_HIT:
            return True, f"关键词命中 {len(hits)} 个: {'/'.join(hits)}"
        return False, f"关键词命中 {len(hits)} 个（需 ≥{MIN_KEYWORD_HIT}）: {'/'.join(hits) if hits else '无'}"

    def pre_commit(self):
        """pre-commit 阶段：预检。记录代码变更待 commit-msg 最终裁决。"""
        files = self.staged_files()
        if not files:
            print("[SIX_STEP] 无暂存文件，跳过")
            return 0
        if not self.has_code_changes(files):
            print(f"[SIX_STEP] 纯文档变更（{len(files)} 个文件），豁免检查")
            return 0
        if os.environ.get("SKIP_SIX_STEP") == "1":
            self.log("SKIP", "SKIP_SIX_STEP=1 豁免（pre-commit 阶段）")
            print("[SIX_STEP] SKIP_SIX_STEP=1 豁免（审计已记录）")
            return 0
        # 有代码变更 → 预检通过，等待 commit-msg 最终裁决
        code_files = [f for f in files if re.search(r"\.py$|\.githooks", f)]
        print(f"[SIX_STEP] 检测到代码级变更（{len(code_files)} 个 .py），等待 commit-msg 六步法裁决…")
        return 0

    def commit_msg(self, msg_file):
        """commit-msg 阶段：最终裁决。此时消息已确定。"""
        msg = self.read_msg_file(msg_file)
        if not msg:
            print("[SIX_STEP] FAIL 无法读取提交消息")
            return 1
        if os.environ.get("SKIP_SIX_STEP") == "1":
            self.log("SKIP", "SKIP_SIX_STEP=1 豁免（commit-msg 阶段）")
            print("[SIX_STEP] SKIP_SIX_STEP=1 豁免（审计已记录）")
            return 0
        # 该阶段也检查暂存区：若纯文档则放行
        files = self.staged_files()
        if files and not self.has_code_changes(files):
            print("[SIX_STEP] 纯文档变更，豁免检查")
            return 0
        ok, detail = self.six_step_evidence(msg)
        if ok:
            print(f"[SIX_STEP] PASS {detail}")
            return 0
        else:
            print(f"[SIX_STEP] FAIL {detail}")
            print("[SIX_STEP] 代码级提交必须包含六步法准入证据：")
            print("[SIX_STEP]   six-step: 1,2,3,4,5,6   （或 six-step: all）")
            print(f"[SIX_STEP]   或包含至少 {MIN_KEYWORD_HIT} 个六步法关键词（理解/拆解/方案/验收/确认…）")
            print("[SIX_STEP] 纯文档提交可设 SKIP_SIX_STEP=1 豁免（会留下审计记录）")
            self.log("BLOCK", f"msg={msg[:120]}")
            return 1


def main():
    ap = argparse.ArgumentParser(description="WinClaw Six-Step Gate")
    ap.add_argument("--pre-commit", action="store_true", help="pre-commit 钩子调用（预检）")
    ap.add_argument("--commit-msg", metavar="FILE", default=None, help="commit-msg 钩子调用（最终裁决），传入消息文件")
    ap.add_argument("--check", action="store_true", help="手动检查模式")
    ap.add_argument("--msg", default=None, help="手动检查时指定消息")
    args = ap.parse_args()

    gate = SixStepGate()
    if args.commit_msg:
        rc = gate.commit_msg(args.commit_msg)
    elif args.pre_commit:
        rc = gate.pre_commit()
    else:
        # 手动检查
        rc = gate.commit_msg(args.msg or "")
    sys.exit(rc)


if __name__ == "__main__":
    main()
